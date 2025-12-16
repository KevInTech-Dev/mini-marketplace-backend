from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    firstname: str
    lastname: str
    email: EmailStr
    password: str
    phone1: str
    phone2: str | None = None
    bio: str | None = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    firstname: str
    lastname: str
    email: EmailStr
    phone1: str
    phone2: str | None
    bio: str | None
    profile_image: str | None

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    firstname: str | None = None
    lastname: str | None = None
    phone1: str | None = None
    phone2: str | None = None
    bio: str | None = None
    profile_image: str | None = None

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str
