import argparse
from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import User

VALID_ROLES = {"admin", "engineer", "viewer"}

def main():
    parser = argparse.ArgumentParser(description="Set an existing user's role (run only from a trusted admin environment)")
    parser.add_argument("--email", required=True)
    parser.add_argument("--role", required=True, choices=sorted(VALID_ROLES))
    args = parser.parse_args()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.email == args.email.strip().lower()))
        if user is None:
            raise SystemExit("User not found. Ask the user to register first.")
        user.role = args.role
        db.commit()
        print(f"Updated {user.email} to role={user.role}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
