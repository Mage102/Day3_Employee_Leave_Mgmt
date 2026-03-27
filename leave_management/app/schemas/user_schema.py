from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.user import UserRole


def _validate_email(email: str) -> str:
    normalized = email.strip().lower()
    if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
        raise ValueError("A valid email address is required.")
    return normalized


class LoginSchema(BaseModel):
    email: str
    password: str = Field(min_length=6, max_length=128)

    _email_validator = field_validator("email")(_validate_email)


class RegisterSchema(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=6, max_length=128)

    _email_validator = field_validator("email")(_validate_email)


class UserCreateSchema(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=6, max_length=128)
    role: UserRole
    department_id: int | None = None

    _email_validator = field_validator("email")(_validate_email)


class UserUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: str | None = None
    password: str | None = Field(default=None, min_length=6, max_length=128)
    role: UserRole | None = None
    department_id: int | None = None

    @field_validator("email")
    @classmethod
    def validate_optional_email(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return _validate_email(value)


class UserReadSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: UserRole
    department_id: int | None


class TokenResponseSchema(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserReadSchema
