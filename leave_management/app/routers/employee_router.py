from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.controllers import employee_controller
from app.database.session import get_db
from app.dependencies.rbac import require_role
from app.models.user import User, UserRole
from app.schemas.leave_schema import LeaveCreateSchema, LeaveReadSchema

router = APIRouter(prefix="/employee", tags=["Employee"])


@router.post("/leaves", response_model=LeaveReadSchema, status_code=status.HTTP_201_CREATED)
def apply_leave(
    payload: LeaveCreateSchema,
    db: Session = Depends(get_db),
    current_employee: User = Depends(require_role(UserRole.EMPLOYEE)),
):
    return employee_controller.apply_leave(db, current_employee, payload)


@router.get("/leaves", response_model=list[LeaveReadSchema])
def list_my_leaves(
    db: Session = Depends(get_db),
    current_employee: User = Depends(require_role(UserRole.EMPLOYEE)),
):
    return employee_controller.list_my_leaves(db, current_employee)
