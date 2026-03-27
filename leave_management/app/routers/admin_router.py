from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import admin_controller
from app.core.pagination import PaginationParams, pagination_params
from app.database.session import get_db
from app.dependencies.rbac import require_role
from app.models.user import User, UserRole
from app.schemas.department_schema import (
    AssignManagerSchema,
    DepartmentCreateSchema,
    DepartmentReadSchema,
    DepartmentUpdateSchema,
)
from app.schemas.leave_schema import LeaveStatusUpdateSchema
from app.schemas.user_schema import UserCreateSchema, UserReadSchema, UserUpdateSchema

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/users", response_model=UserReadSchema, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreateSchema,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.create_user(db, payload)


@router.get("/users")
def list_users(
    params: PaginationParams = Depends(pagination_params),
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.list_users(db, page=params.page, size=params.size)


@router.get("/users/{user_id}", response_model=UserReadSchema)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.get_user(db, user_id)


@router.put("/users/{user_id}", response_model=UserReadSchema)
def update_user(
    user_id: int,
    payload: UserUpdateSchema,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.update_user(db, user_id, payload)


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.delete_user(db, user_id)


@router.post(
    "/departments",
    response_model=DepartmentReadSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_department(
    payload: DepartmentCreateSchema,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.create_department(db, payload)


@router.get("/departments")
def list_departments(
    params: PaginationParams = Depends(pagination_params),
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.list_departments(db, page=params.page, size=params.size)


@router.get("/departments/{department_id}", response_model=DepartmentReadSchema)
def get_department(
    department_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.get_department(db, department_id)


@router.put("/departments/{department_id}", response_model=DepartmentReadSchema)
def update_department(
    department_id: int,
    payload: DepartmentUpdateSchema,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.update_department(db, department_id, payload)


@router.put("/departments/{department_id}/manager", response_model=DepartmentReadSchema)
def assign_manager(
    department_id: int,
    payload: AssignManagerSchema,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.assign_manager(db, department_id, payload)


@router.delete("/departments/{department_id}")
def delete_department(
    department_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.delete_department(db, department_id)


@router.get("/leaves")
def list_leaves(
    params: PaginationParams = Depends(pagination_params),
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.list_leaves(db, page=params.page, size=params.size)


@router.patch("/leaves/{leave_id}/status")
def override_leave_status(
    leave_id: int,
    payload: LeaveStatusUpdateSchema,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.override_leave_status(db, current_admin, leave_id, payload)


@router.get("/reports/leave-stats")
def get_company_report(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.ADMIN)),
):
    return admin_controller.get_company_report(db)
