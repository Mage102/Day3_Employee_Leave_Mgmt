from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.leave_schema import LeaveCreateSchema
from app.services.leave_service import LeaveService


def apply_leave(db: Session, employee: User, payload: LeaveCreateSchema):
    return LeaveService(db).apply_leave(employee, payload)


def list_my_leaves(db: Session, employee: User):
    return LeaveService(db).get_employee_leaves(employee)
