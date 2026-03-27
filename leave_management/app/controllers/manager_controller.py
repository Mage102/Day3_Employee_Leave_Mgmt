from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.leave_schema import LeaveStatusUpdateSchema
from app.services.leave_service import LeaveService
from app.services.user_service import UserService


def list_department_employees(db: Session, manager: User):
    if manager.department_id is None:
        return []
    return UserService(db).list_department_users(manager.department_id)


def list_department_leaves(db: Session, manager: User, *, page: int, size: int):
    return LeaveService(db).manager_list_leaves(manager, page=page, size=size)


def update_leave_status(
    db: Session,
    manager: User,
    leave_id: int,
    payload: LeaveStatusUpdateSchema,
):
    return LeaveService(db).manager_update_leave_status(manager, leave_id, payload)


def get_department_report(db: Session, manager: User):
    return LeaveService(db).department_leave_report(manager)
