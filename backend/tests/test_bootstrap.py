import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.bootstrap import ensure_bootstrap_admin
from app.database import Base
from app.models import User
from app.security import verify_password

@pytest.fixture()
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        yield db
    engine.dispose()

def test_creates_bootstrap_admin(db_session):
    user = ensure_bootstrap_admin(db_session, " OWNER@example.com ", "a-strong-password-123")
    db_session.commit()
    stored = db_session.scalar(select(User).where(User.email == "owner@example.com"))
    assert stored is not None
    assert stored.role == "admin"
    assert verify_password("a-strong-password-123", stored.password_hash)
    assert stored.password_hash != "a-strong-password-123"

def test_promotes_configured_existing_user(db_session):
    db_session.add(User(email="owner@example.com", password_hash="placeholder", role="viewer"))
    db_session.commit()
    user = ensure_bootstrap_admin(db_session, "owner@example.com", "a-strong-password-123")
    db_session.commit()
    assert user.role == "admin"
    assert verify_password("a-strong-password-123", user.password_hash)

def test_rejects_short_bootstrap_password(db_session):
    with pytest.raises(ValueError, match="at least 12"):
        ensure_bootstrap_admin(db_session, "owner@example.com", "too-short")
