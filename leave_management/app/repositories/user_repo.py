from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.department import Department
from app.models.user import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        return self.db.scalar(query)

    def list_all(self, *, offset: int, limit: int) -> list[User]:
        query = select(User).order_by(User.id).offset(offset).limit(limit)
        return list(self.db.scalars(query).all())

    def count_all(self) -> int:
        query = select(func.count()).select_from(User)
        return self.db.scalar(query) or 0

    def list_by_department(self, department_id: int) -> list[User]:
        query = select(User).where(User.department_id == department_id).order_by(User.id)
        return list(self.db.scalars(query).all())

    def update(self, user: User, **data: object) -> User:
        for key, value in data.items():
            setattr(user, key, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        managed_departments = self.db.scalars(
            select(Department).where(Department.manager_id == user.id)
        ).all()
        for department in managed_departments:
            department.manager_id = None
        self.db.delete(user)
        self.db.commit()
