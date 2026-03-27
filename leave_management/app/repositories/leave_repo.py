from __future__ import annotations

from datetime import date

from sqlalchemy import and_, func, not_, or_, select
from sqlalchemy.orm import Session

from app.models.leave_request import LeaveRequest, LeaveStatus
from app.models.user import User


class LeaveRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, leave_request: LeaveRequest) -> LeaveRequest:
        self.db.add(leave_request)
        self.db.commit()
        self.db.refresh(leave_request)
        return leave_request

    def get_by_id(self, leave_id: int) -> LeaveRequest | None:
        return self.db.get(LeaveRequest, leave_id)

    def list_all(self, *, offset: int, limit: int) -> list[LeaveRequest]:
        query = (
            select(LeaveRequest)
            .order_by(LeaveRequest.created_at.desc(), LeaveRequest.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(query).all())

    def count_all(self) -> int:
        query = select(func.count()).select_from(LeaveRequest)
        return self.db.scalar(query) or 0

    def list_by_employee(self, employee_id: int) -> list[LeaveRequest]:
        query = (
            select(LeaveRequest)
            .where(LeaveRequest.employee_id == employee_id)
            .order_by(LeaveRequest.created_at.desc(), LeaveRequest.id.desc())
        )
        return list(self.db.scalars(query).all())

    def list_by_department(
        self,
        *,
        department_id: int,
        offset: int,
        limit: int,
    ) -> list[LeaveRequest]:
        query = (
            select(LeaveRequest)
            .join(User, User.id == LeaveRequest.employee_id)
            .where(User.department_id == department_id)
            .order_by(LeaveRequest.created_at.desc(), LeaveRequest.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(query).all())

    def count_by_department(self, department_id: int) -> int:
        query = (
            select(func.count())
            .select_from(LeaveRequest)
            .join(User, User.id == LeaveRequest.employee_id)
            .where(User.department_id == department_id)
        )
        return self.db.scalar(query) or 0

    def has_overlap(self, *, employee_id: int, start_date: date, end_date: date) -> bool:
        query = (
            select(LeaveRequest.id)
            .where(
                LeaveRequest.employee_id == employee_id,
                LeaveRequest.status != LeaveStatus.REJECTED,
                not_(
                    or_(
                        LeaveRequest.end_date < start_date,
                        LeaveRequest.start_date > end_date,
                    )
                ),
            )
            .limit(1)
        )
        return self.db.scalar(query) is not None

    def update(self, leave_request: LeaveRequest, **data: object) -> LeaveRequest:
        for key, value in data.items():
            setattr(leave_request, key, value)
        self.db.commit()
        self.db.refresh(leave_request)
        return leave_request

    def delete(self, leave_request: LeaveRequest) -> None:
        self.db.delete(leave_request)
        self.db.commit()

    def status_counts(self) -> dict[str, int]:
        query = select(LeaveRequest.status, func.count()).group_by(LeaveRequest.status)
        rows = self.db.execute(query).all()
        counts = {status.value: total for status, total in rows}
        return {
            LeaveStatus.PENDING.value: counts.get(LeaveStatus.PENDING.value, 0),
            LeaveStatus.APPROVED.value: counts.get(LeaveStatus.APPROVED.value, 0),
            LeaveStatus.REJECTED.value: counts.get(LeaveStatus.REJECTED.value, 0),
        }

    def status_counts_by_department(self, department_id: int) -> dict[str, int]:
        query = (
            select(LeaveRequest.status, func.count())
            .join(User, User.id == LeaveRequest.employee_id)
            .where(User.department_id == department_id)
            .group_by(LeaveRequest.status)
        )
        rows = self.db.execute(query).all()
        counts = {status.value: total for status, total in rows}
        return {
            LeaveStatus.PENDING.value: counts.get(LeaveStatus.PENDING.value, 0),
            LeaveStatus.APPROVED.value: counts.get(LeaveStatus.APPROVED.value, 0),
            LeaveStatus.REJECTED.value: counts.get(LeaveStatus.REJECTED.value, 0),
        }
