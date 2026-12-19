import uuid
from passlib.context import CryptContext
from backend.app.database.database import session
from backend.app.models.user import User
from backend.app.enum.UserRole import UserRole

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def seed_admin():
    db = session()
    try:
        existing = db.query(User).filter(User.role == UserRole.ADMIN).first()
        if existing:
            print("✅ Admin already exists:", existing.email)
            return
        password = "password"
        admin = User(
            id=str(uuid.uuid4()),
            name="Administrator",
            email="admin@supplychain.com",
            password = pwd_context.hash(password[:72]),
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin)
        db.commit()
        print("✅ Admin created successfully!")
        print("📧 Email registered succesfully")
        print("🔑 Password: password")
    finally:
        db.close()

if __name__ == "__main__":
    seed_admin()