from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User, UserRole
from app.repositories.user_repo import UserRepository
from app.schemas.user_schema import LoginSchema, RegisterSchema, TokenResponseSchema, UserReadSchema


class AuthService:
    def __init__(self, db: Session) -> None:
        self.user_repo = UserRepository(db)

    def register_employee(self, payload: RegisterSchema) -> TokenResponseSchema:
        existing_user = self.user_repo.get_by_email(payload.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email already exists.",
            )

        user = User(
            name=payload.name.strip(),
            email=payload.email.strip().lower(),
            password=hash_password(payload.password),
            role=UserRole.EMPLOYEE,
        )
        created_user = self.user_repo.create(user)
        return self._build_token_response(created_user)

    def login(self, payload: LoginSchema) -> TokenResponseSchema:
        user = self.user_repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )
        return self._build_token_response(user)

    def seed_default_admin(self, *, name: str, email: str, password: str) -> None:
        existing_admin = self.user_repo.get_by_email(email)
        if existing_admin:
            return

        default_admin = User(
            name=name,
            email=email.lower(),
            password=hash_password(password),
            role=UserRole.ADMIN,
        )
        self.user_repo.create(default_admin)

    def _build_token_response(self, user: User) -> TokenResponseSchema:
        token = create_access_token(subject=str(user.id), role=user.role.value)
        return TokenResponseSchema(
            access_token=token,
            user=UserReadSchema.model_validate(user),
        )
