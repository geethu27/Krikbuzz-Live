"""Authentication and controlled admin seeding service."""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User

logger = logging.getLogger(__name__)


def register_fan(db: Session, email: str, password: str, name: str) -> User:
    """Create a new user with the 'fan' role (never admin via public signup)."""
    normalized_email = email.strip().lower()
    user = User(
        name=name.strip(),
        email=normalized_email,
        password_hash=hash_password(password),
        role="fan",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Verify credentials and return User if valid, else None."""
    normalized_email = email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def issue_token_for_user(user: User) -> str:
    """Generate JWT access token for an authenticated user."""
    return create_access_token(subject=str(user.id), role=user.role)


def seed_admin_user(db: Session) -> None:
    """Provision the environment-configured admin user if not already present."""
    settings = get_settings()
    admin_email = settings.admin_email.strip().lower()
    if not admin_email or not settings.admin_password:
        return
    existing = db.query(User).filter(User.email == admin_email).first()
    if existing is None:
        admin = User(
            name=settings.admin_name.strip() or "Match Admin",
            email=admin_email,
            password_hash=hash_password(settings.admin_password),
            role="admin",
        )
        db.add(admin)
        db.commit()
        logger.info("Seeded environment-configured admin account: %s", admin_email)
