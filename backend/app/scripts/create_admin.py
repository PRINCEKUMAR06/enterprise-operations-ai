import argparse
from getpass import getpass
from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password

def main():
    parser = argparse.ArgumentParser(description="Create the first administrator account")
    parser.add_argument("--email", required=True)
    args = parser.parse_args()
    password = getpass("Admin password (minimum 12 characters): ")
    if len(password) < 12:
        raise SystemExit("Password must be at least 12 characters")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        email = args.email.strip().lower()
        user = db.scalar(select(User).where(User.email == email))
        if user:
            user.password_hash = hash_password(password)
            user.role = "admin"
        else:
            user = User(email=email, password_hash=hash_password(password), role="admin")
            db.add(user)
        db.commit()
        print(f"Administrator ready: {email}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
