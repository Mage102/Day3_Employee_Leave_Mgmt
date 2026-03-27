from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.pagination import build_page
from app.models.department import Department
from app.models.user import UserRole
from app.repositories.department_repo import DepartmentRepository
from app.repositories.user_repo import UserRepository
from app.schemas.department_schema import (
    AssignManagerSchema,
    DepartmentCreateSchema,
    DepartmentReadSchema,
    DepartmentUpdateSchema,
)


class DepartmentService:
    def __init__(self, db: Session) -> None:
        self.department_repo = DepartmentRepository(db)
        self.user_repo = UserRepository(db)

    def create_department(self, payload: DepartmentCreateSchema) -> DepartmentReadSchema:
        if self.department_repo.get_by_name(payload.name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A department with this name already exists.",
            )

        department = self.department_repo.create(Department(name=payload.name.strip()))
        return DepartmentReadSchema.model_validate(department)

    def list_departments(self, *, page: int, size: int) -> dict:
        departments = self.department_repo.list_all(offset=(page - 1) * size, limit=size)
        total = self.department_repo.count_all()
        return build_page(
            items=[
                DepartmentReadSchema.model_validate(department).model_dump()
                for department in departments
            ],
            total=total,
            page=page,
            size=size,
        )

    def get_department(self, department_id: int) -> DepartmentReadSchema:
        department = self._get_department_or_404(department_id)
        return DepartmentReadSchema.model_validate(department)

    def update_department(
        self,
        department_id: int,
        payload: DepartmentUpdateSchema,
    ) -> DepartmentReadSchema:
        department = self._get_department_or_404(department_id)
        data = payload.model_dump(exclude_unset=True)

        name = data.get("name")
        if name:
            existing_department = self.department_repo.get_by_name(name)
            if existing_department and existing_department.id != department_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A department with this name already exists.",
                )

        updated_department = self.department_repo.update(department, **data)
        return DepartmentReadSchema.model_validate(updated_department)

    def assign_manager(
        self,
        department_id: int,
        payload: AssignManagerSchema,
    ) -> DepartmentReadSchema:
        department = self._get_department_or_404(department_id)
        manager = self.user_repo.get_by_id(payload.manager_id)
        if not manager or manager.role != UserRole.MANAGER:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected user is not a manager.",
            )

        manager.department_id = department.id
        updated_department = self.department_repo.update(department, manager_id=manager.id)
        return DepartmentReadSchema.model_validate(updated_department)

    def delete_department(self, department_id: int) -> dict:
        department = self._get_department_or_404(department_id)
        if department.employees:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete a department that still has employees.",
            )
        self.department_repo.delete(department)
        return {"message": "Department deleted successfully."}

    def _get_department_or_404(self, department_id: int) -> Department:
        department = self.department_repo.get_by_id(department_id)
        if not department:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found.",
            )
        return department
