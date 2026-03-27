from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.department import Department


class DepartmentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, department: Department) -> Department:
        self.db.add(department)
        self.db.commit()
        self.db.refresh(department)
        return department

    def get_by_id(self, department_id: int) -> Department | None:
        return self.db.get(Department, department_id)

    def get_by_name(self, name: str) -> Department | None:
        query = select(Department).where(func.lower(Department.name) == name.lower())
        return self.db.scalar(query)

    def list_all(self, *, offset: int, limit: int) -> list[Department]:
        query = select(Department).order_by(Department.id).offset(offset).limit(limit)
        return list(self.db.scalars(query).all())

    def count_all(self) -> int:
        query = select(func.count()).select_from(Department)
        return self.db.scalar(query) or 0

    def update(self, department: Department, **data: object) -> Department:
        for key, value in data.items():
            setattr(department, key, value)
        self.db.commit()
        self.db.refresh(department)
        return department

    def delete(self, department: Department) -> None:
        self.db.delete(department)
        self.db.commit()
