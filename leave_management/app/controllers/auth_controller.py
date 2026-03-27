from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.user_schema import LoginSchema, RegisterSchema
from app.services.auth_service import AuthService


def register_user(db: Session, payload: RegisterSchema):
    return AuthService(db).register_employee(payload)


def login_user(db: Session, payload: LoginSchema):
    return AuthService(db).login(payload)
