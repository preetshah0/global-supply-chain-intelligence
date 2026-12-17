from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.controllers.auth_controller import (
    admin_login,
    login,
    logout,
    refresh,
    register,
)
from backend.app.database.database import get_db
from backend.app.database.schemas.organization import OrganizationCreate
from backend.app.database.schemas.user import (
    LoginRequest,
    LogoutRequest,
    UserCreate,
)
from backend.app.enum.UserRole import UserRole
from backend.app.models.user import User
from backend.app.utils.ApiResponse import (
    forbidden_response,
    conflict_response,
    error_response,
    not_found_response,
    success_response,
    unauthorized_response,
)
from backend.app.utils.auth_utils import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
async def register_route(
    payload: UserCreate,
    org_payload: OrganizationCreate,
    db: Session = Depends(get_db),
):
    if db.query(User).filter(User.email == payload.email).first():
        await conflict_response("Email already registered")
    if payload.phone_number and db.query(User).filter(User.phone_number == payload.phone_number).first():
        await conflict_response("Phone number already registered")

    result = await register(db=db, payload=payload, org_payload=org_payload)
    if not result:
        await error_response("Registration failed")
    return await success_response(
        message="User registered successfully",
        data=result,
    )


@router.post("/login")
async def login_route(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email, User.role == UserRole.USER).first()
    if not user:
        await not_found_response("Email not found")
    if not user.is_active:
        await forbidden_response("Account is inactive")

    result = await login(db=db, email=payload.email, password=payload.password)
    if result is False:
        await forbidden_response("Your account has been suspended. Please contact administrator.")
    if not result:
        await unauthorized_response("Invalid credentials")
    return await success_response(
        message="Login successful",
        data=result,
    )


@router.post("/admin/login")
async def admin_login_route(payload: LoginRequest, db: Session = Depends(get_db)):
    admin = db.query(User).filter(User.email == payload.email, User.role == UserRole.ADMIN).first()
    if not admin:
        await not_found_response("Email not found")
    if not admin.is_active:
        await forbidden_response("Account is inactive")

    result = await admin_login(db=db, email=payload.email, password=payload.password)
    if not result:
        await unauthorized_response("Invalid credentials")
    return await success_response(
        message="Admin login successful",
        data=result,
    )


@router.post("/refresh")
async def refresh_route(payload: LogoutRequest, db: Session = Depends(get_db)):
    if not payload.refresh_token:
        await error_response("Refresh token is required")

    result = await refresh(db=db, refresh_token=payload.refresh_token)
    if not result:
        await unauthorized_response("Invalid or expired refresh token")
    return await success_response(
        message="Token refreshed successfully",
        data=result,
    )


@router.post("/logout", dependencies=[Depends(get_current_user)])
async def logout_route(
    payload: LogoutRequest,
    db: Session = Depends(get_db),
):
    if not payload.refresh_token:
        await error_response("Refresh token is required")

    await logout(db=db, payload=payload)
    return await success_response(message="Logged out successfully")
