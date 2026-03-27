from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.pagination import build_page
from app.core.security import hash_password
from app.models.user import User
from app.repositories.department_repo import DepartmentRepository
from app.repositories.user_repo import UserRepository
from app.schemas.user_schema import UserCreateSchema, UserReadSchema, UserUpdateSchema


class UserService:
    def __init__(self, db: Session) -> None:
        self.user_repo = UserRepository(db)
        self.department_repo = DepartmentRepository(db)

    def create_user(self, payload: UserCreateSchema) -> UserReadSchema:
        if self.user_repo.get_by_email(payload.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email already exists.",
            )

        if payload.department_id is not None and not self.department_repo.get_by_id(payload.department_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found.",
            )

        user = User(
            name=payload.name.strip(),
            email=payload.email.strip().lower(),
            password=hash_password(payload.password),
            role=payload.role,
            department_id=payload.department_id,
        )
        created_user = self.user_repo.create(user)
        return UserReadSchema.model_validate(created_user)

    def list_users(self, *, page: int, size: int) -> dict:
        users = self.user_repo.list_all(offset=(page - 1) * size, limit=size)
        total = self.user_repo.count_all()
        return build_page(
            items=[UserReadSchema.model_validate(user).model_dump() for user in users],
            total=total,
            page=page,
            size=size,
        )

    def get_user(self, user_id: int) -> UserReadSchema:
        user = self._get_user_or_404(user_id)
        return UserReadSchema.model_validate(user)

    def update_user(self, user_id: int, payload: UserUpdateSchema) -> UserReadSchema:
        user = self._get_user_or_404(user_id)
        data = payload.model_dump(exclude_unset=True)

        email = data.get("email")
        if email:
            existing_user = self.user_repo.get_by_email(email)
            if existing_user and existing_user.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A user with this email already exists.",
                )

        department_id = data.get("department_id")
        if department_id is not None and not self.department_repo.get_by_id(department_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found.",
            )

        if "password" in data:
            data["password"] = hash_password(data["password"])

        updated_user = self.user_repo.update(user, **data)
        return UserReadSchema.model_validate(updated_user)

    def delete_user(self, user_id: int) -> dict:
        user = self._get_user_or_404(user_id)
        if user.leave_requests:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete a user who already has leave requests.",
            )
        self.user_repo.delete(user)
        return {"message": "User deleted successfully."}

    def list_department_users(self, department_id: int) -> list[UserReadSchema]:
        users = self.user_repo.list_by_department(department_id)
        return [UserReadSchema.model_validate(user) for user in users]

    def _get_user_or_404(self, user_id: int) -> User:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        return user
