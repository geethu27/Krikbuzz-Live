"""Pytest fixtures for isolated backend API and WebSocket testing."""

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

TEST_DB_PATH = BACKEND_DIR / "test_krikbuzz.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"
os.environ["SIMULATOR_AUTOSTART"] = "false"
os.environ["GEMINI_API_KEY"] = ""

from app.core.config import get_settings

get_settings.cache_clear()

from app.database import session as db_session_module
from app.database.base import Base
from app.main import app
from app.services.auth_service import seed_admin_user
from app.services.rate_limiter import chat_rate_limiter
from app.simulator.engine import ensure_demo_match


@pytest.fixture(scope="function", autouse=True)
def reset_test_db():
    """Recreate all tables and seed demo match + admin before each test."""
    if TEST_DB_PATH.exists():
        db_session_module.engine.dispose()
        TEST_DB_PATH.unlink()

    test_engine = create_engine(
        f"sqlite:///{TEST_DB_PATH.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )

    @event.listens_for(test_engine, "connect")
    def _pragma(dbapi_conn, _rec):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    db_session_module.engine = test_engine
    db_session_module.SessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine, future=True
    )

    # Also update imported SessionLocal references in modules
    import app.main as main_mod
    import app.simulator.engine as sim_mod
    import app.websockets.router as ws_router_mod
    import app.ai.commentary as comm_mod

    main_mod.engine = test_engine
    main_mod.SessionLocal = db_session_module.SessionLocal
    sim_mod.SessionLocal = db_session_module.SessionLocal
    ws_router_mod.SessionLocal = db_session_module.SessionLocal
    comm_mod.SessionLocal = db_session_module.SessionLocal

    Base.metadata.create_all(bind=test_engine)
    with db_session_module.SessionLocal() as db:
        seed_admin_user(db)
        ensure_demo_match(db)

    chat_rate_limiter.reset()
    from app.simulator.engine import ball_simulator
    ball_simulator._last_seq_seen = 0
    yield
    test_engine.dispose()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture()
def client():
    """Return FastAPI TestClient with lifespan active."""
    with TestClient(app) as c:
        yield c
