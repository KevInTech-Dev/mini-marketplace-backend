from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate, UserLogin, ForgotPasswordRequest, ResetPasswordRequest, ChangePasswordRequest
from app.models.user import User
from app.models.password_reset import PasswordReset
from app.core.database import SessionLocal
from app.core.security import hash_password, verify_password, create_access_token
from app.core.validators import validate_password, validate_phone
from app.core.config import settings
from app.core.email import send_reset_password_email
from app.deps import get_db, get_current_user
from datetime import datetime, timedelta
import secrets

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    validate_password(user.password)
    validate_phone(user.phone1)
    
    if user.phone2:
        validate_phone(user.phone2)
    
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé")

    new_user = User(
        firstname=user.firstname,
        lastname=user.lastname,
        email=user.email,
        password=hash_password(user.password),
        phone1=user.phone1,
        phone2=user.phone2,
        bio=user.bio
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Compte créé avec succès", "user_id": new_user.id}

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")

    token = create_access_token({"sub": str(db_user.id)})
    return {"access_token": token, "token_type": "bearer", "user_id": db_user.id}

@router.post("/logout")
def logout():
    return {"message": "Déconnexion réussie"}

@router.post("/forgot-password")
async def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        return {"message": "Si cet email existe, un lien de réinitialisation a été envoyé"}
    
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=settings.RESET_PASSWORD_EXPIRE_HOURS)
    
    reset_record = PasswordReset(user_id=user.id, token=token, expires_at=expires_at)
    db.add(reset_record)
    db.commit()
    
    reset_link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    await send_reset_password_email(user.email, reset_link, user.firstname)
    
    return {"message": "Si cet email existe, un lien de réinitialisation a été envoyé"}

@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    validate_password(req.new_password)
    
    reset_record = db.query(PasswordReset).filter(PasswordReset.token == req.token).first()
    if not reset_record:
        raise HTTPException(status_code=400, detail="Token invalide ou expiré")
    
    if reset_record.expires_at < datetime.utcnow():
        db.delete(reset_record)
        db.commit()
        raise HTTPException(status_code=400, detail="Token expiré")
    
    user = db.query(User).filter(User.id == reset_record.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="Utilisateur non trouvé")
    
    user.password = hash_password(req.new_password)
    db.add(user)
    db.delete(reset_record)
    db.commit()
    
    return {"message": "Mot de passe réinitialisé avec succès"}

@router.post("/change-password")
def change_password(req: ChangePasswordRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    validate_password(req.new_password)
    
    if not verify_password(req.old_password, current_user.password):
        raise HTTPException(status_code=401, detail="Ancien mot de passe incorrect")
    
    current_user.password = hash_password(req.new_password)
    db.add(current_user)
    db.commit()
    
    return {"message": "Mot de passe modifié avec succès"}
