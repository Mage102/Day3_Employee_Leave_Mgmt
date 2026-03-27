from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import manager_controller
from app.core.pagination import PaginationParams, pagination_params
from app.database.session import get_db
from app.dependencies.rbac import require_role
from app.models.user import User, UserRole
from app.schemas.leave_schema import LeaveStatusUpdateSchema
from app.schemas.user_schema import UserReadSchema

router = APIRouter(prefix="/manager", tags=["Manager"])


@router.get("/employees", response_model=list[UserReadSchema])
def list_department_employees(
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.list_department_employees(db, current_manager)


@router.get("/leaves")
def list_department_leaves(
    params: PaginationParams = Depends(pagination_params),
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.list_department_leaves(
        db,
        current_manager,
        page=params.page,
        size=params.size,
    )


@router.patch("/leaves/{leave_id}/status")
def update_leave_status(
    leave_id: int,
    payload: LeaveStatusUpdateSchema,
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.update_leave_status(db, current_manager, leave_id, payload)


@router.get("/reports/leave-stats")
def get_department_report(
    db: Session = Depends(get_db),
    current_manager: User = Depends(require_role(UserRole.MANAGER)),
):
    return manager_controller.get_department_report(db, current_manager)
