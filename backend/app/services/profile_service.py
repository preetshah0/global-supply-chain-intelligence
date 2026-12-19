from sqlalchemy.orm import Session

from backend.app.database.schemas.profile import (
    AdminProfileResponse,
    AdminProfileUpdateRequest,
    UserProfileResponse,
    UserProfileUpdateRequest,
)
from backend.app.models.user import User
from backend.app.repositories import profile_repository
from backend.app.utils.auth_utils import hash_password, verify_password


async def get_user_profile_service(db: Session, user_id: str):
    user = await profile_repository.get_user_with_org_by_id(db, user_id)
    if not user:
        return None
    return UserProfileResponse.model_validate(user)


async def get_admin_profile_service(db: Session, user_id: str):
    user = await profile_repository.get_admin_by_id(db, user_id)
    if not user:
        return None
    return AdminProfileResponse.model_validate(user)


async def apply_profile_updates(db: Session, current_user: User, payload):
    update_data = payload.model_dump(
        exclude_unset=True,
        exclude={"organization", "current_password", "new_password"},
    )

    if "email" in update_data and update_data["email"] is not None:
        if await profile_repository.get_user_by_email_excluding_id(
            db, update_data["email"], current_user.id
        ):
            return None

    if "phone_number" in update_data and update_data["phone_number"] is not None:
        if await profile_repository.get_user_by_phone_excluding_id(
            db, update_data["phone_number"], current_user.id
        ):
            return None

    if payload.new_password is not None:
        if not payload.current_password:
            return False
        if not await verify_password(payload.current_password, current_user.password):
            return False
        if payload.current_password == payload.new_password:
            return False
        current_user.password = await hash_password(payload.new_password)

    for field, value in update_data.items():
        setattr(current_user, field, value)

    return True


async def update_user_profile_service(
    db: Session, current_user: User, payload: UserProfileUpdateRequest
):
    status = await apply_profile_updates(db, current_user, payload)
    if status is not True:
        return status

    if payload.organization is not None and current_user.organization:
        org_data = payload.organization.model_dump(exclude_unset=True)
        for field, value in org_data.items():
            setattr(current_user.organization, field, value)

    await profile_repository.save_profile_changes(db, current_user)
    return UserProfileResponse.model_validate(current_user)


async def update_admin_profile_service(
    db: Session, current_admin: User, payload: AdminProfileUpdateRequest
):
    status = await apply_profile_updates(db, current_admin, payload)
    if status is not True:
        return status

    await profile_repository.save_profile_changes(db, current_admin)
    return AdminProfileResponse.model_validate(current_admin)
