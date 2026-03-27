from __future__ import annotations

from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.pagination import build_page
from app.models.leave_request import LeaveRequest, LeaveStatus
from app.models.user import User, UserRole
from app.repositories.department_repo import DepartmentRepository
from app.repositories.leave_repo import LeaveRepository
from app.schemas.department_schema import DepartmentReportSchema
from app.schemas.leave_schema import LeaveCreateSchema, LeaveReadSchema, LeaveStatusUpdateSchema


class LeaveService:
    def __init__(self, db: Session) -> None:
        self.leave_repo = LeaveRepository(db)
        self.department_repo = DepartmentRepository(db)

    def apply_leave(self, employee: User, payload: LeaveCreateSchema) -> LeaveReadSchema:
        if employee.role != UserRole.EMPLOYEE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only employees can apply for leave.",
            )

        if employee.department_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Employee must be assigned to a department before applying for leave.",
            )

        if payload.start_date < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Leave start date cannot be in the past.",
            )

        if self.leave_repo.has_overlap(
            employee_id=employee.id,
            start_date=payload.start_date,
            end_date=payload.end_date,
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Overlapping leave request already exists.",
            )

        leave_request = LeaveRequest(
            employee_id=employee.id,
            start_date=payload.start_date,
            end_date=payload.end_date,
            reason=payload.reason.strip(),
            status=LeaveStatus.PENDING,
        )
        created_leave = self.leave_repo.create(leave_request)
        return LeaveReadSchema.model_validate(created_leave)

    def get_employee_leaves(self, employee: User) -> list[LeaveReadSchema]:
        leaves = self.leave_repo.list_by_employee(employee.id)
        return [LeaveReadSchema.model_validate(leave) for leave in leaves]

    def list_all_leaves(self, *, page: int, size: int) -> dict:
        leaves = self.leave_repo.list_all(offset=(page - 1) * size, limit=size)
        total = self.leave_repo.count_all()
        return build_page(
            items=[LeaveReadSchema.model_validate(leave).model_dump() for leave in leaves],
            total=total,
            page=page,
            size=size,
        )

    def manager_list_leaves(self, manager: User, *, page: int, size: int) -> dict:
        department_id = self._get_manager_department_id(manager)
        leaves = self.leave_repo.list_by_department(
            department_id=department_id,
            offset=(page - 1) * size,
            limit=size,
        )
        total = self.leave_repo.count_by_department(department_id)
        return build_page(
            items=[LeaveReadSchema.model_validate(leave).model_dump() for leave in leaves],
            total=total,
            page=page,
            size=size,
        )

    def manager_update_leave_status(
        self,
        manager: User,
        leave_id: int,
        payload: LeaveStatusUpdateSchema,
    ) -> LeaveReadSchema:
        if payload.status == LeaveStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Managers can only approve or reject leave requests.",
            )

        department_id = self._get_manager_department_id(manager)
        leave_request = self._get_leave_or_404(leave_id)
        if leave_request.employee.department_id != department_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Leave request does not belong to your department.",
            )
        if leave_request.status != LeaveStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only pending leave requests can be updated.",
            )

        updated_leave = self.leave_repo.update(
            leave_request,
            status=payload.status,
            approved_by=manager.id,
        )
        return LeaveReadSchema.model_validate(updated_leave)

    def admin_override_leave_status(
        self,
        admin: User,
        leave_id: int,
        payload: LeaveStatusUpdateSchema,
    ) -> LeaveReadSchema:
        leave_request = self._get_leave_or_404(leave_id)
        approved_by = None if payload.status == LeaveStatus.PENDING else admin.id
        updated_leave = self.leave_repo.update(
            leave_request,
            status=payload.status,
            approved_by=approved_by,
        )
        return LeaveReadSchema.model_validate(updated_leave)

    def company_leave_report(self) -> dict:
        counts = self.leave_repo.status_counts()
        department_total = self.department_repo.count_all()
        departments = self.department_repo.list_all(offset=0, limit=max(department_total, 1))
        department_reports = []
        for department in departments:
            department_counts = self.leave_repo.status_counts_by_department(department.id)
            department_reports.append(
                DepartmentReportSchema(
                    department_id=department.id,
                    department_name=department.name,
                    total=sum(department_counts.values()),
                    pending=department_counts[LeaveStatus.PENDING.value],
                    approved=department_counts[LeaveStatus.APPROVED.value],
                    rejected=department_counts[LeaveStatus.REJECTED.value],
                ).model_dump()
            )

        return {
            "total": sum(counts.values()),
            "pending": counts[LeaveStatus.PENDING.value],
            "approved": counts[LeaveStatus.APPROVED.value],
            "rejected": counts[LeaveStatus.REJECTED.value],
            "departments": department_reports,
        }

    def department_leave_report(self, manager: User) -> dict:
        department_id = self._get_manager_department_id(manager)
        department = self.department_repo.get_by_id(department_id)
        counts = self.leave_repo.status_counts_by_department(department_id)
        return {
            "department_id": department_id,
            "department_name": department.name if department else "Unknown",
            "total": sum(counts.values()),
            "pending": counts[LeaveStatus.PENDING.value],
            "approved": counts[LeaveStatus.APPROVED.value],
            "rejected": counts[LeaveStatus.REJECTED.value],
        }

    def _get_leave_or_404(self, leave_id: int) -> LeaveRequest:
        leave_request = self.leave_repo.get_by_id(leave_id)
        if not leave_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Leave request not found.",
            )
        return leave_request

    @staticmethod
    def _get_manager_department_id(manager: User) -> int:
        if manager.role != UserRole.MANAGER or manager.department_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Manager must be assigned to a department.",
            )
        return manager.department_id
