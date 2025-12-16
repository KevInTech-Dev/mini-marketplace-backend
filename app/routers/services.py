from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.models.service import Service, Category
from app.models.user import User
from app.schemas.service import ServiceCreate, ServiceUpdate, ServiceResponse, ServiceDetailResponse
from app.deps import get_db, get_current_user
from pathlib import Path
import os
import uuid
from PIL import Image
import io

router = APIRouter(prefix="/services", tags=["Services"])

UPLOAD_DIR = Path("uploads/services")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.get("/", response_model=list[ServiceResponse])
def list_services(
    category_id: int = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    location: str = Query(None),
    search: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Service).filter(Service.is_active == True)
    
    if category_id:
        query = query.filter(Service.category_id == category_id)
    
    if min_price is not None:
        query = query.filter(Service.price >= min_price)
    
    if max_price is not None:
        query = query.filter(Service.price <= max_price)
    
    if location:
        query = query.filter(Service.location.ilike(f"%{location}%"))
    
    if search:
        query = query.filter(
            or_(
                Service.title.ilike(f"%{search}%"),
                Service.description.ilike(f"%{search}%")
            )
        )
    
    return query.all()

@router.post("/", response_model=ServiceResponse)
async def create_service(
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    category_id: int = Form(...),
    location: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Catégorie non trouvée")

    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")

    try:
        contents = await file.read()
        img = Image.open(io.BytesIO(contents))
        img.thumbnail((1000, 1000))

        filename = f"{uuid.uuid4().hex}.jpg"
        filepath = UPLOAD_DIR / filename
        img.save(filepath, "JPEG", quality=85)

        new_service = Service(
            title=title,
            description=description,
            price=price,
            category_id=category_id,
            location=location,
            images=filename,
            user_id=current_user.id,
            is_active=True
        )
        db.add(new_service)
        db.commit()
        db.refresh(new_service)
        return new_service
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur lors du traitement de l'image: {str(e)}")

@router.get("/{service_id}", response_model=ServiceDetailResponse)
def get_service(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service non trouvé")
    return service

@router.put("/{service_id}", response_model=ServiceResponse)
def update_service(service_id: int, service_data: ServiceUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service non trouvé")
    
    if service.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Vous ne pouvez modifier que vos propres services")
    
    if service_data.title:
        service.title = service_data.title
    if service_data.description:
        service.description = service_data.description
    if service_data.price is not None:
        service.price = service_data.price
    if service_data.category_id:
        category = db.query(Category).filter(Category.id == service_data.category_id).first()
        if not category:
            raise HTTPException(status_code=404, detail="Catégorie non trouvée")
        service.category_id = service_data.category_id
    if service_data.location:
        service.location = service_data.location
    if service_data.is_active is not None:
        service.is_active = service_data.is_active
    if service_data.images:
        service.images = service_data.images
    
    db.add(service)
    db.commit()
    db.refresh(service)
    return service

@router.delete("/{service_id}")
def delete_service(service_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service non trouvé")
    
    if service.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Vous ne pouvez supprimer que vos propres services")
    
    db.delete(service)
    db.commit()
    return {"message": "Service supprimé avec succès"}

@router.patch("/{service_id}/toggle")
def toggle_service(service_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service non trouvé")
    
    if service.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Vous ne pouvez modifier que vos propres services")
    
    service.is_active = not service.is_active
    db.add(service)
    db.commit()
    db.refresh(service)
    return {"message": f"Service {'activé' if service.is_active else 'désactivé'}", "is_active": service.is_active}

@router.get("/user/{user_id}/services", response_model=list[ServiceResponse])
def get_user_services(user_id: int, db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.user_id == user_id, Service.is_active == True).all()

@router.get("/my/services", response_model=list[ServiceResponse])
def get_my_services(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.user_id == current_user.id).all()

@router.put("/{service_id}/image")
async def update_service_image(service_id: int, file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service non trouvé")
    
    if service.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Vous ne pouvez modifier que vos propres services")
    
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")
    
    try:
        contents = await file.read()
        img = Image.open(io.BytesIO(contents))
        
        img.thumbnail((1000, 1000))
        
        filename = f"{service_id}_{uuid.uuid4().hex}.jpg"
        filepath = UPLOAD_DIR / filename
        
        img.save(filepath, "JPEG", quality=85)
        
        service.images = filename
        db.add(service)
        db.commit()
        
        return {"message": "Image uploadée avec succès", "filename": filename}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur lors du téléchargement: {str(e)}")

@router.get("/image/{filename}")
def get_service_image(filename: str):
    filepath = UPLOAD_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image non trouvée")
    return FileResponse(filepath)
