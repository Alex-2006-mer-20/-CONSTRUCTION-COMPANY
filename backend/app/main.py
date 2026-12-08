import logging
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from .rate_limit import limiter
from typing import List
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.security import (hash_password, verify_password, create_access_token)
from app.dependencies import get_current_user, require_admin, get_optional_current_user
from .calculator import calculate_cost
from . import models, schemas
from .database import get_db
from .uploads import UPLOAD_DIR, save_image


app = FastAPI(title="СтройПрофи Москва API")

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.mount("/uploads",StaticFiles(directory=str(UPLOAD_DIR)),name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],)

logger = logging.getLogger(__name__)


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(
    request: Request,
    exc: SQLAlchemyError
):
    logger.error(
        "Database error: %s",
        type(exc).__name__
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Ошибка базы данных. Попробуйте позже"
        }
    )

@app.get("/api/services",
         response_model=List[schemas.ServiceOut],
         )
def list_services(db: Session = Depends(get_db)):
    return db.query(models.Service).all()


@app.get("/api/projects",
         response_model=List[schemas.ProjectOut],
         )
def list_projects(db: Session = Depends(get_db)):
    return db.query(models.Project).filter(models.Project.is_published.is_(True)).all()


@app.post("/api/applications",
          response_model=schemas.ApplicationOut,
          )
@limiter.limit("5/minute")
def create_application(request: Request,
    payload: schemas.ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: models.User | None = Depends(
        get_optional_current_user
    )
):
    estimated_cost = None

    if (payload.service_id is None) != (payload.quantity is None):
        raise HTTPException(
            status_code=422,
            detail="Необходимо указать услугу и количество"
        )

    if payload.service_id is not None:
        service = db.get(models.Service, payload.service_id)

        if service is None:
            raise HTTPException(
                status_code=404,
                detail="Услуга не найдена"
            )

        discount_percent = (
            current_user.discount_percent
            if current_user else 0
        )

        result = calculate_cost(
            price_per_unit=service.price_per_unit,
            quantity=payload.quantity,
            discount_percent=discount_percent
        )

        estimated_cost = result["total"]

    new_app = models.Application(
        **payload.model_dump(exclude={"service_id", "quantity"}),
        user_id=current_user.id if current_user else None,
        estimated_cost=estimated_cost
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app


@app.post(
    "/api/auth/register",
    response_model=schemas.UserOut,
    status_code=201
)
@limiter.limit("5/minute")
def register(
    request: Request,
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    email = user.email.lower()

    existing_user = db.scalar(
        select(models.User).where(models.User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Пользователь с такой почтой уже существует"
        )

    new_user = models.User(
        name=user.name,
        email=email,
        password_hash=hash_password(user.password),
        role="user",
        is_active=True
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Не удалось зарегистрировать пользователя"
        )

    db.refresh(new_user)

    return new_user


@app.post("/api/auth/login", response_model=schemas.Token)
@limiter.limit("10/minute")
def login(
    request: Request,
    user: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    db_user = db.scalar(
        select(models.User).where(
            models.User.email == user.email.lower()
        )
    )

    if not db_user or not verify_password(
        user.password, db_user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Неверная почта или пароль"
        )

    if not db_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Аккаунт заблокирован"
        )

    token = create_access_token(db_user.id)

    return schemas.Token(access_token=token)


@app.get("/api/auth/me", response_model=schemas.UserOut)
def get_me(
    current_user: models.User = Depends(get_current_user)
):
    return current_user


@app.get("/api/admin/check")
def check_admin(
    admin: models.User = Depends(require_admin)
):
    return {"message": "Доступ разрешён"}


@app.get("/api/admin/applications",
         response_model=List[schemas.ApplicationOut],
         dependencies=[Depends(require_admin)],
         )
def admin_list_applications(db: Session = Depends(get_db)):
    return db.query(models.Application).order_by(models.Application.created_at.desc()).all()


@app.patch("/api/admin/applications/{app_id}",
           response_model=schemas.ApplicationOut,
           dependencies=[Depends(require_admin)],
           )
def admin_update_status(app_id: int,
                        payload: schemas.StatusUpdate,
                        db: Session = Depends(get_db),
                        ):
    item = db.query(models.Application).filter(models.Application.id == app_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    item.status = payload.status
    db.commit()
    db.refresh(item)
    return item


@app.get("/api/admin/projects",
    response_model=List[schemas.ProjectOut],
    dependencies=[Depends(require_admin)],
)
def admin_list_projects(db: Session = Depends(get_db)):
    query = select(models.Project).order_by(models.Project.id.desc())

    return db.scalars(query).all()


@app.post("/api/admin/projects",
          response_model=schemas.ProjectOut,
          dependencies=[Depends(require_admin)],
)
def add_project(payload: schemas.ProjectCreate,
                db: Session = Depends(get_db),
):
    new_project = models.Project(**payload.model_dump())
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project


@app.patch("/api/admin/projects/{project_id}",
           response_model=schemas.ProjectOut,
           dependencies=[Depends(require_admin)],
)
def update_projects(project_id: int,
                    payload: schemas.ProjectUpdate,
                    db: Session = Depends(get_db)
):
    item = db.query(models.Project).filter(models.Project.id == project_id).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Проект не найден")

    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"Поле {field} не может быть null",
            )

    for field, value in changes.items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@app.post("/api/admin/services",
          response_model=schemas.ServiceOut,
          dependencies=[Depends(require_admin)],
)
def admin_create_service(payload: schemas.ServiceCreate,
                         db: Session = Depends(get_db),
):
    srv = models.Service(**payload.model_dump())
    db.add(srv)
    db.commit()
    db.refresh(srv)
    return srv


@app.patch("/api/admin/services/{service_id}",
    response_model=schemas.ServiceOut,
    dependencies=[Depends(require_admin)]
)
def admin_update_service(service_id: int,
    payload: schemas.ServiceUpdate,
    db: Session = Depends(get_db)
):
    service = db.get(models.Service, service_id)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Услуга не найдена"
        )

    changes = payload.model_dump(exclude_unset=True)

    for field, value in changes.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"Поле {field} не может быть null"
            )

    for field, value in changes.items():
        setattr(service, field, value)

    db.commit()
    db.refresh(service)

    return service


@app.delete("/api/admin/projects/{project_id}",
    dependencies=[Depends(require_admin)])
def admin_delete_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.get(models.Project, project_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Проект не найден"
        )

    db.delete(project)
    db.commit()

    return {"message": "Проект успешно удалён"}


@app.delete("/api/admin/services/{service_id}",
            dependencies=[Depends(require_admin)],)
def delete_service(service_id: int, db: Session = Depends(get_db)):
    service = db.query(models.Service).filter(
        models.Service.id == service_id).first()

    if not service:
        raise HTTPException(status_code=404, detail= "услуга не найденна")
    db.delete(service)
    db.commit()
    return {"message": "Услуга удаленна"}


@app.get("/api/admin/users",
    response_model=List[schemas.UserOut],
    dependencies=[Depends(require_admin)]
)
def admin_list_users(db: Session = Depends(get_db)):
    query = select(models.User).where(
        models.User.role == "user"
    )

    return db.scalars(query).all()


@app.patch("/api/admin/users/{user_id}/discount",
    response_model=schemas.UserOut,
    dependencies=[Depends(require_admin)]
)
def admin_update_discount(user_id: int,
    payload: schemas.DiscountUpdate,
    db: Session = Depends(get_db)
):
    user = db.get(models.User, user_id)

    if user is None or user.role != "user":
        raise HTTPException(
            status_code=404,
            detail="Клиент не найден"
        )

    user.discount_percent = payload.discount_percent

    db.commit()
    db.refresh(user)

    return user


@app.get("/api/admin/users/{user_id}/applications",
    response_model=List[schemas.ApplicationOut],
    dependencies=[Depends(require_admin)]
)
def admin_user_applications(user_id: int,
    db: Session = Depends(get_db)
):
    user = db.get(models.User, user_id)

    if user is None or user.role != "user":
        raise HTTPException(
            status_code=404,
            detail="Клиент не найден"
        )

    query = (
        select(models.Application)
        .where(models.Application.user_id == user_id)
        .order_by(models.Application.created_at.desc())
    )

    return db.scalars(query).all()


@app.post("/api/calculator", response_model=schemas.CalculatorResponse)
def calculate(
    payload: schemas.CalculatorRequest,
    db: Session = Depends(get_db),
    current_user: models.User | None = Depends(get_optional_current_user)
):
    service = db.get(models.Service, payload.service_id)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Услуга не найдена"
        )

    discount_percent = (
        current_user.discount_percent
        if current_user else 0
    )

    result = calculate_cost(
        price_per_unit=service.price_per_unit,
        quantity=payload.quantity,
        discount_percent=discount_percent
    )

    return {
        "service_id": service.id,
        "service_title": service.title,
        "unit": service.unit,
        "quantity": payload.quantity,
        "price_per_unit": service.price_per_unit,
        **result
    }

@app.post("/api/admin/upload",
    dependencies=[Depends(require_admin)],
    status_code=201
)
async def upload_image(
    file: UploadFile = File(...)
):
    image_url = await save_image(file)

    return {"image_url": image_url}