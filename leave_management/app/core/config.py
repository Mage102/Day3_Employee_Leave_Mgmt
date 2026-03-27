from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _load_env_file() -> None:
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


@dataclass(frozen=True)
class Settings:
    app_name: str
    api_prefix: str
    database_url: str
    secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int
    default_admin_name: str
    default_admin_email: str
    default_admin_password: str
    default_page_size: int
    max_page_size: int


@lru_cache
def get_settings() -> Settings:
    _load_env_file()
    return Settings(
        app_name=os.getenv("APP_NAME", "Enterprise Leave Management System"),
        api_prefix=os.getenv("API_PREFIX", "/api"),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./leave_management.db"),
        secret_key=os.getenv("SECRET_KEY", "change-this-secret-key"),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120")),
        default_admin_name=os.getenv("DEFAULT_ADMIN_NAME", "System Admin"),
        default_admin_email=os.getenv("DEFAULT_ADMIN_EMAIL", "admin@elms.local"),
        default_admin_password=os.getenv("DEFAULT_ADMIN_PASSWORD", "Admin@123"),
        default_page_size=int(os.getenv("DEFAULT_PAGE_SIZE", "10")),
        max_page_size=int(os.getenv("MAX_PAGE_SIZE", "50")),
    )
