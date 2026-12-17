from datetime import datetime
from sqlalchemy.orm import Session

from backend.app.models.organization import Organization
from backend.app.models.user import User
from backend.app.models.user_refresh_token import UserRefreshToken


async def get_user_by_email(db: Session, email: str) -> str | None:
    return db.query(User.email).filter(User.email == email).scalar()


async def get_user_by_phone(db: Session, phone_number: str) -> str | None:
    return db.query(User.phone_number).filter(User.phone_number == phone_number).scalar()


async def create_organization(db: Session, organization: Organization) -> Organization:
    db.add(organization)
    db.flush()
    return organization


async def create_user(db: Session, user: User) -> User:
    db.add(user)
    db.flush()
    return user


async def create_refresh_token_record(
    db: Session, token_record: UserRefreshToken
) -> UserRefreshToken:
    db.add(token_record)
    db.commit()
    db.refresh(token_record)
    return token_record


async def get_refresh_token(db: Session, refresh_token: str) -> UserRefreshToken | None:
    return (
        db.query(UserRefreshToken)
        .filter(UserRefreshToken.token == refresh_token)
        .first()
    )


async def delete_refresh_token(db: Session, token_record: UserRefreshToken) -> None:
    db.delete(token_record)
    db.commit()


async def update_refresh_token_expiry(
    db: Session, token_record: UserRefreshToken, expires_at: datetime
) -> None:
    token_record.expires_at = expires_at
    db.commit()
