from sqlalchemy.orm import Session, joinedload

from backend.app.enum.UserRole import UserRole
from backend.app.models.user import User


async def get_user_with_org_by_id(db: Session, user_id: str) -> User | None:
    return (
        db.query(User)
        .options(joinedload(User.organization))
        .filter(
            User.id == user_id,
            User.role == UserRole.USER,
            User.deleted_at.is_(None),
        )
        .first()
    )


async def get_admin_by_id(db: Session, user_id: str) -> User | None:
    return (
        db.query(User)
        .filter(
            User.id == user_id,
            User.role == UserRole.ADMIN,
            User.deleted_at.is_(None),
        )
        .first()
    )


async def get_user_by_email_excluding_id(
    db: Session, email: str, user_id: str
) -> User | None:
    return db.query(User).filter(User.email == email, User.id != user_id).first()


async def get_user_by_phone_excluding_id(
    db: Session, phone_number: str, user_id: str
) -> User | None:
    return (
        db.query(User)
        .filter(User.phone_number == phone_number, User.id != user_id)
        .first()
    )


async def save_profile_changes(db: Session, user: User) -> User:
    db.commit()
    db.refresh(user)
    return user
