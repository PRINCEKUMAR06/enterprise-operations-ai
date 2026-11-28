from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import User
from .security import hash_password, verify_password

def ensure_bootstrap_admin(db: Session, email: str, password: str) -> User:
    """Create or reconcile the explicitly configured first admin account."""
    normalized_email = email.strip().lower()
    if not normalized_email or "@" not in normalized_email:
        raise ValueError("BOOTSTRAP_ADMIN_EMAIL must be a valid email address")
    if len(password) < 12:
        raise ValueError("BOOTSTRAP_ADMIN_PASSWORD must contain at least 12 characters")
    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None:
        user = User(email=normalized_email, password_hash=hash_password(password), role="admin")
        db.add(user)
    else:
        if not verify_password(password, user.password_hash):
            user.password_hash = hash_password(password)
        user.role = "admin"
    return user
