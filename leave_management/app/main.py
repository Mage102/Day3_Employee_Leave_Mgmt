from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import get_settings
from app.database.base import Base
from app.database.session import SessionLocal, engine
from app.middleware.exception_handler import register_exception_handlers
from app.middleware.logging import LoggingMiddleware
from app.routers.admin_router import router as admin_router
from app.routers.auth_router import router as auth_router
from app.routers.employee_router import router as employee_router
from app.routers.manager_router import router as manager_router
from app.services.auth_service import AuthService

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        AuthService(db).seed_default_admin(
            name=settings.default_admin_name,
            email=settings.default_admin_email,
            password=settings.default_admin_password,
        )
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.add_middleware(LoggingMiddleware)
    register_exception_handlers(app)

    app.include_router(auth_router, prefix=settings.api_prefix)
    app.include_router(admin_router, prefix=settings.api_prefix)
    app.include_router(manager_router, prefix=settings.api_prefix)
    app.include_router(employee_router, prefix=settings.api_prefix)

    @app.get("/")
    def root() -> dict[str, str]:
        return {
            "message": f"{settings.app_name} API is running.",
            "docs": "/docs",
        }

    return app


app = create_app()
