from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class DepartmentCreateSchema(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class DepartmentUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)


class AssignManagerSchema(BaseModel):
    manager_id: int


class DepartmentReadSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    manager_id: int | None


class DepartmentReportSchema(BaseModel):
    department_id: int
    department_name: str
    total: int
    pending: int
    approved: int
    rejected: int
