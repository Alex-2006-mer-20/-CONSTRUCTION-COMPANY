from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from decimal import Decimal


class ServiceCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    category: str = Field(min_length=1, max_length=100)
    description: str = Field( min_length=1)
    price_per_unit: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    unit: Literal["м²", "м³", "пог. м", "шт."] = "м²"
    image_url: Optional[str] = "https://placehold.co"

class ServiceUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, min_length=1)
    price_per_unit: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    unit: Literal["м²", "м³", "пог. м", "шт."] | None = None
    image_url: str | None = Field(default=None, max_length=255)

class ServiceOut(ServiceCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(BaseModel):
    title: str
    location: str
    area_sqm: float
    description: str
    image_url: str


class ProjectOut(ProjectCreate):
    id: int
    is_published: bool

    model_config = ConfigDict(from_attributes=True)


class ProjectUpdate(BaseModel):
    title: str | None = None
    location: str | None = None
    area_sqm: float| None = None
    description: str | None = None
    image_url: str | None = None
    is_published: bool | None = None


class ApplicationCreate(BaseModel):
    client_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=6, max_length=30)
    email: EmailStr | None = Field(default=None, max_length=100)
    description: str = Field(..., min_length=5)
    service_id: int | None = Field(default=None, gt=0)
    quantity: Decimal | None = Field(default=None,gt=0,max_digits=10,decimal_places=2)


class ApplicationOut(ApplicationCreate):
    id: int
    user_id: int | None
    status: str
    created_at: datetime
    estimated_cost: float | None = None

    model_config = ConfigDict(from_attributes=True)

class StatusUpdate(BaseModel):
    status: str


class UserLogin(BaseModel):
    email: EmailStr = Field(max_length=100)
    password: str


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    email: EmailStr = Field(max_length=100)


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
    discount_percent: int

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DiscountUpdate(BaseModel):
    discount_percent: int = Field(ge=0, le=100)


class CalculatorRequest(BaseModel):
    service_id: int = Field(gt=0)
    quantity: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )


class CalculatorResponse(BaseModel):
    service_id: int
    service_title: str
    unit: str
    quantity: Decimal
    price_per_unit: Decimal
    subtotal: Decimal
    discount_percent: int
    discount_amount: Decimal
    total: Decimal