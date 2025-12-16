from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.deps import get_current_user, get_db
from app.core.validators import validate_phone
from pathlib import Path
import os
import uuid
from PIL import Image
import io

router = APIRouter(prefix="/users", tags=["Users"])

UPLOAD_DIR = Path("uploads/profiles")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserResponse)
def update_profile(user_data: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user_data.firstname:
        current_user.firstname = user_data.firstname
    if user_data.lastname:
        current_user.lastname = user_data.lastname
    if user_data.phone1:
        validate_phone(user_data.phone1)
        current_user.phone1 = user_data.phone1
    if user_data.phone2 is not None:
        if user_data.phone2:
            validate_phone(user_data.phone2)
        current_user.phone2 = user_data.phone2
    if user_data.bio is not None:
        current_user.bio = user_data.bio
    if user_data.profile_image:
        current_user.profile_image = user_data.profile_image
    
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user

@router.post("/upload-profile-image")
async def upload_profile_image(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")
    
    try:
        contents = await file.read()
        img = Image.open(io.BytesIO(contents))
        
        img.thumbnail((500, 500))
        
        filename = f"{current_user.id}_{uuid.uuid4().hex}.jpg"
        filepath = UPLOAD_DIR / filename
        
        img.save(filepath, "JPEG", quality=85)
        
        current_user.profile_image = filename
        db.add(current_user)
        db.commit()
        
        return {"message": "Image uploadée avec succès", "filename": filename}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur lors du téléchargement: {str(e)}")

@router.get("/profile-image/{filename}")
def get_profile_image(filename: str):
    filepath = UPLOAD_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image non trouvée")
    return FileResponse(filepath)

@router.delete("/me")
def delete_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.profile_image:
        filepath = UPLOAD_DIR / current_user.profile_image
        if filepath.exists():
            filepath.unlink()
    
    db.delete(current_user)
    db.commit()
    return {"message": "Compte supprimé avec succès"}

@router.get("/dashboard")
def get_dashboard(current_user: User = Depends(get_current_user)):
    return {
        "user": {
            "id": current_user.id,
            "firstname": current_user.firstname,
            "lastname": current_user.lastname,
            "email": current_user.email,
            "profile_image": current_user.profile_image,
        },
        "quick_access": {
            "my_services": "/services/my",
            "requested_services": "/services/requested",
            "messages": "/messages",
            "account": "/users/me"
        }
    }
