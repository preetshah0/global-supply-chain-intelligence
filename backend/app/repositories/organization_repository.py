from sqlalchemy.orm import Session, contains_eager

from backend.app.enum.UserRole import UserRole
from backend.app.models.organization import Organization
from backend.app.models.user import User


async def list_organizations_with_users(db: Session) -> list[User]:
    return (
        db.query(User)
        .join(Organization, User.organization_id == Organization.id)
        .options(contains_eager(User.organization))
        .filter(
            User.role == UserRole.USER,
            User.deleted_at.is_(None),
            Organization.deleted_at.is_(None),
        )
        .order_by(Organization.created_at.desc())
        .all()
    )


async def get_organization_with_user_by_id(
    db: Session, org_id: str
) -> User | None:
    return (
        db.query(User)
        .join(Organization, User.organization_id == Organization.id)
        .options(contains_eager(User.organization))
        .filter(
            User.organization_id == org_id,
            User.role == UserRole.USER,
            User.deleted_at.is_(None),
            Organization.deleted_at.is_(None),
        )
        .first()
    )


async def toggle_user_active_status(db: Session, user: User) -> User:
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user
