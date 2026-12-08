import re
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator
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


class ProjectOut(BaseModel):
    id: int
    title: str
    location: str
    area_sqm: float
    description: str
    image_url: str
    is_published: bool

    model_config = ConfigDict(from_attributes=True)


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    location: str | None = Field(default=None, min_length=2, max_length=150)
    area_sqm: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    description: str | None = Field(default=None, min_length=5)
    image_url: str | None = Field(default=None, min_length=1, max_length=255)
    is_published: bool | None = None


class ApplicationCreate(BaseModel):
    client_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=6, max_length=30)
    email: EmailStr | None = Field(default=None, max_length=100)
    description: str = Field(..., min_length=5)
    service_id: int | None = Field(default=None, gt=0)
    quantity: Decimal | None = Field(default=None,gt=0,max_digits=10,decimal_places=2)
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        value = value.strip()
        if not re.fullmatch(r"\+?[0-9 ()-]+", value):
            raise ValueError(
                "Номер телефона содержит недопустимые символы"
            )
        digits = re.sub(r"\D", "", value)
        if not 10 <= len(digits) <= 15:
            raise ValueError(
                "Номер телефона должен содержать от 10 до 15 цифр"
            )
        return value

class ApplicationOut(BaseModel):
    id: int
    user_id: int | None
    client_name: str
    phone: str
    email: EmailStr | None
    description: str
    service_id: int | None = None
    quantity: Decimal | None = None
    status: str
    created_at: datetime
    estimated_cost: float | None = None

    model_config = ConfigDict(from_attributes=True)

class StatusUpdate(BaseModel):
    status: Literal[
        "Новая заявка",
        "В работе",
        "Завершена"
    ]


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