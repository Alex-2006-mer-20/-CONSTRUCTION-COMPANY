from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean, CheckConstraint, ForeignKey
from .database import Base

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    price_per_sqm = Column(Float, nullable=False)  # Тариф за 1 кв.м для калькулятора
    image_url = Column(String(255), default="/images/default-service.jpg")

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    location = Column(String(150), nullable=False)
    area_sqm = Column(Float, nullable=False)
    description = Column(Text, nullable=False)
    image_url = Column(String(255), nullable=False)
    is_published = Column(Boolean, nullable=False, default=False)

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", name="fk_applications_user_id"), nullable=True, index=True)
    client_name = Column(String(100), nullable=False)
    phone = Column(String(30), nullable=False)
    email = Column(String(100), nullable=True)
    description = Column(Text, nullable=False)
    estimated_cost = Column(Float, nullable=True)
    status = Column(String(30), default="Новая заявка")
    created_at = Column(DateTime, default=datetime.utcnow)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("discount_percent BETWEEN 0 AND 100",name="ck_users_discount_percent"),)
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="user")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    discount_percent = Column(Integer, nullable=False, default=0, server_default="0")




