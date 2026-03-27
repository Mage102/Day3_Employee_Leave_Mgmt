from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


from app.models.department import Department  # noqa: E402,F401
from app.models.leave_request import LeaveRequest  # noqa: E402,F401
from app.models.user import User  # noqa: E402,F401
