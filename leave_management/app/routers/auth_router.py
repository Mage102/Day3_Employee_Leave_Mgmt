from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import auth_controller
from app.database.session import get_db
from app.dependencies.rbac import get_current_user
from app.models.user import User
from app.schemas.user_schema import LoginSchema, RegisterSchema, TokenResponseSchema, UserReadSchema

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponseSchema, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterSchema, db: Session = Depends(get_db)):
    return auth_controller.register_user(db, payload)


@router.post("/login", response_model=TokenResponseSchema)
def login(payload: LoginSchema, db: Session = Depends(get_db)):
    return auth_controller.login_user(db, payload)


@router.get("/me", response_model=UserReadSchema)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user
