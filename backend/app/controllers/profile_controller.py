from sqlalchemy.orm import Session

from backend.app.database.schemas.profile import (
    AdminProfileUpdateRequest,
    UserProfileUpdateRequest,
)
from backend.app.models.user import User
from backend.app.services import profile_service


async def get_user_profile(db: Session, user_id: str):
    return await profile_service.get_user_profile_service(db, user_id)


async def get_admin_profile(db: Session, user_id: str):
    return await profile_service.get_admin_profile_service(db, user_id)


async def update_user_profile(
    db: Session, current_user: User, payload: UserProfileUpdateRequest
):
    return await profile_service.update_user_profile_service(db, current_user, payload)


async def update_admin_profile(
    db: Session, current_admin: User, payload: AdminProfileUpdateRequest
):
    return await profile_service.update_admin_profile_service(
        db, current_admin, payload
    )
