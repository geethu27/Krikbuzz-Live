"""FastAPI application entrypoint for Krikbuzz Live."""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import admin, ai, auth, chat, health, matches, portal, predictions
from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.database.base import Base
from app.database.session import SessionLocal, engine
import app.models  # noqa: F401
from app.services.auth_service import seed_admin_user
from app.services.seed_portal import seed_portal_data
from app.simulator.engine import ball_simulator, ensure_demo_match
from app.websockets import router as ws_router

settings = get_settings()
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)

IS_VERCEL = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))


def _init_database_and_seeds() -> None:
    """Create tables and seed initial records without crashing cold starts."""
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        logger.exception("Database create_all failed during startup.")
        return

    try:
        with SessionLocal() as db:
            for step_name, fn in (
                ("seed_admin_user", seed_admin_user),
                ("ensure_demo_match", ensure_demo_match),
                ("seed_portal_data", seed_portal_data),
            ):
                try:
                    fn(db)
                except Exception:
                    db.rollback()
                    logger.exception("Startup step %s failed.", step_name)
    except Exception:
        logger.exception("Failed to open DB session during startup.")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database schema, seed demo match/admin/portal, and manage simulator lifecycle."""
    _init_database_and_seeds()

    run_simulator = bool(settings.simulator_autostart) and not IS_VERCEL
    if run_simulator:
        ball_simulator.start()
    elif IS_VERCEL:
        logger.info("Running on Vercel; skipping background ball_simulator loop.")

    logger.info(
        "Krikbuzz Live backend ready (db=%s, vercel=%s)",
        "sqlite" if settings.is_sqlite else "postgresql",
        IS_VERCEL,
    )
    try:
        yield
    finally:
        if run_simulator:
            await ball_simulator.stop()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Real-time cricket match centre with AI commentary, grounded Q&A, predictions, and fan chat.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    """Return safe error response without exposing internal stack traces."""
    logger.exception("Unhandled server error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(matches.router)
app.include_router(portal.router)
app.include_router(predictions.router)
app.include_router(chat.router)
app.include_router(ai.router)
app.include_router(admin.router)

if not IS_VERCEL:
    app.include_router(ws_router.router)
