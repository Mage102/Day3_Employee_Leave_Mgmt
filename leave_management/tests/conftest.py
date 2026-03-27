from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app.main as main_module
from app.database.base import Base
from app.database.session import get_db

TEST_DB_PATH = Path("test_elms.db")
TEST_DATABASE_URL = f"sqlite:///./{TEST_DB_PATH.name}"


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    test_engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    original_engine = main_module.engine
    original_session_local = main_module.SessionLocal

    main_module.engine = test_engine
    main_module.SessionLocal = testing_session_local

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    main_module.app.dependency_overrides[get_db] = override_get_db

    with TestClient(main_module.app) as test_client:
        yield test_client

    main_module.app.dependency_overrides.clear()
    test_engine.dispose()
    main_module.engine = original_engine
    main_module.SessionLocal = original_session_local
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
