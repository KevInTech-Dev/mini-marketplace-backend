from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True

class ServiceCreate(BaseModel):
    title: str
    description: str
    price: float
    category_id: int
    location: str
    images: Optional[str] = None

class ServiceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[int] = None
    location: Optional[str] = None
    is_active: Optional[bool] = None
    images: Optional[str] = None

class ServiceResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    category_id: int
    location: str
    is_active: bool
    images: Optional[str]
    user_id: int

    class Config:
        from_attributes = True

class ServiceDetailResponse(ServiceResponse):
    created_at: datetime
    updated_at: datetime
