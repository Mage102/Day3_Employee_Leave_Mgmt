from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.leave_request import LeaveStatus


class LeaveCreateSchema(BaseModel):
    start_date: date
    end_date: date
    reason: str = Field(min_length=3, max_length=500)

    @model_validator(mode="after")
    def validate_dates(self) -> "LeaveCreateSchema":
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be earlier than start date.")
        return self


class LeaveStatusUpdateSchema(BaseModel):
    status: LeaveStatus


class LeaveReadSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: int
    start_date: date
    end_date: date
    reason: str
    status: LeaveStatus
    approved_by: int | None
    created_at: datetime


class LeaveReportSchema(BaseModel):
    total: int
    pending: int
    approved: int
    rejected: int
