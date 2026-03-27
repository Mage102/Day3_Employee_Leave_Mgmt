from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.department_schema import (
    AssignManagerSchema,
    DepartmentCreateSchema,
    DepartmentUpdateSchema,
)
from app.schemas.leave_schema import LeaveStatusUpdateSchema
from app.schemas.user_schema import UserCreateSchema, UserUpdateSchema
from app.services.department_service import DepartmentService
from app.services.leave_service import LeaveService
from app.services.user_service import UserService


def create_user(db: Session, payload: UserCreateSchema):
    return UserService(db).create_user(payload)


def list_users(db: Session, *, page: int, size: int):
    return UserService(db).list_users(page=page, size=size)


def get_user(db: Session, user_id: int):
    return UserService(db).get_user(user_id)


def update_user(db: Session, user_id: int, payload: UserUpdateSchema):
    return UserService(db).update_user(user_id, payload)


def delete_user(db: Session, user_id: int):
    return UserService(db).delete_user(user_id)


def create_department(db: Session, payload: DepartmentCreateSchema):
    return DepartmentService(db).create_department(payload)


def list_departments(db: Session, *, page: int, size: int):
    return DepartmentService(db).list_departments(page=page, size=size)


def get_department(db: Session, department_id: int):
    return DepartmentService(db).get_department(department_id)


def update_department(db: Session, department_id: int, payload: DepartmentUpdateSchema):
    return DepartmentService(db).update_department(department_id, payload)


def assign_manager(db: Session, department_id: int, payload: AssignManagerSchema):
    return DepartmentService(db).assign_manager(department_id, payload)


def delete_department(db: Session, department_id: int):
    return DepartmentService(db).delete_department(department_id)


def list_leaves(db: Session, *, page: int, size: int):
    return LeaveService(db).list_all_leaves(page=page, size=size)


def override_leave_status(db: Session, admin: User, leave_id: int, payload: LeaveStatusUpdateSchema):
    return LeaveService(db).admin_override_leave_status(admin, leave_id, payload)


def get_company_report(db: Session):
    return LeaveService(db).company_leave_report()
