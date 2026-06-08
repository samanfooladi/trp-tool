# -*- coding: utf-8 -*-
"""Create tables and the first admin account.

Run from the backend/ directory:  python -m app.seed
"""
from .config import settings
from .database import Base, SessionLocal, engine
from .models import User
from .security import hash_password


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == settings.admin_username).first()
        if existing:
            print(f"ℹ️  Admin '{settings.admin_username}' already exists — skipping.")
            return
        admin = User(
            username=settings.admin_username,
            full_name=settings.admin_full_name,
            role="admin",
            password_hash=hash_password(settings.admin_password),
        )
        db.add(admin)
        db.commit()
        print(f"✅  Admin created: {settings.admin_username} / {settings.admin_password}")
        print("    Change this password after first login.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
