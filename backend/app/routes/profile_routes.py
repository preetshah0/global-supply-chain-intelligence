from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.controllers.auth_controller import require_admin, require_user
from backend.app.controllers.profile_controller import (
    get_admin_profile,
    get_user_profile,
    update_admin_profile,
    update_user_profile,
)
from backend.app.database.database import get_db
from backend.app.database.schemas.profile import (
    AdminProfileUpdateRequest,
    UserProfileUpdateRequest,
)
from backend.app.models.user import User
from backend.app.utils.ApiResponse import (
    conflict_response,
    error_response,
    not_found_response,
    success_response,
)

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("")
async def get_profile_route(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user),
):
    profile = await get_user_profile(db=db, user_id=current_user.id)
    if not profile:
        await not_found_response("Profile not found")
    return await success_response(message="Profile fetched successfully", data=profile)


@router.get("/admin")
async def get_admin_profile_route(
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
):
    profile = await get_admin_profile(db=db, user_id=current_admin.id)
    if not profile:
        await not_found_response("Admin profile not found")
    return await success_response(
        message="Admin profile fetched successfully", data=profile
    )


@router.put("")
async def update_user_profile_route(
    payload: UserProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_user),
):
    updated = await update_user_profile(db=db, current_user=current_user, payload=payload)
    if updated is False:
        await error_response("Invalid current password or new password")
    if updated is None:
        await conflict_response("Email or phone number already in use")
    return await success_response(message="Profile updated successfully", data=updated)


@router.put("/admin")
async def update_admin_profile_route(
    payload: AdminProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
):
    updated = await update_admin_profile(
        db=db, current_admin=current_admin, payload=payload
    )
    if updated is False:
        await error_response("Invalid current password or new password")
    if updated is None:
        await conflict_response("Email or phone number already in use")
    return await success_response(
        message="Admin profile updated successfully", data=updated
    )
