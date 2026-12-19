from datetime import datetime, timedelta
import jwt
from sqlalchemy.orm import Session

from backend.app.core.settings import settings
from backend.app.database.schemas.organization import OrganizationCreate
from backend.app.database.schemas.user import (
    AuthTokenResponse,
    AuthUserResponse,
    LogoutRequest,
    UserCreate,
)
from backend.app.enum.UserRole import UserRole
from backend.app.models.organization import Organization
from backend.app.models.user import User
from backend.app.models.user_refresh_token import UserRefreshToken
from backend.app.repositories import auth_repository
from backend.app.utils.auth_utils import (
    authenticate_user,
    create_access_token,
    create_refresh_token,
    get_user_by_id,
    hash_password,
)


async def register_service(
    db: Session, payload: UserCreate, org_payload: OrganizationCreate
):
    if await auth_repository.get_user_by_email(db, payload.email):
        return False

    if payload.phone_number and await auth_repository.get_user_by_phone(
        db, payload.phone_number
    ):
        return False

    organization = Organization(
        company_name=org_payload.company_name,
        industry=org_payload.industry,
        country=org_payload.country,
        state=org_payload.state,
        city=org_payload.city,
        postal_code=org_payload.postal_code,
        currency=org_payload.currency,
    )
    await auth_repository.create_organization(db, organization)
    if not organization.id:
        db.rollback()
        return None

    user = User(
        email=payload.email,
        password=await hash_password(payload.password),
        name=payload.name,
        phone_number=payload.phone_number,
        role=UserRole.USER,
        is_active=True,
        address=payload.address,
        organization_id=organization.id,
    )
    await auth_repository.create_user(db, user)
    if not user.id:
        db.rollback()
        return None

    access_token = await create_access_token({"sub": user.id})
    refresh_token = await create_refresh_token({"sub": user.id})
    if not access_token or not refresh_token:
        db.rollback()
        return None

    token_record = UserRefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow()
        + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
    )
    await auth_repository.create_refresh_token_record(db, token_record)
    db.refresh(user)

    return AuthTokenResponse(
        access_token=access_token,
        user=AuthUserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            organization_id=user.organization_id,
        ),
    )


async def login_service(
    db: Session, email: str, password: str, role: UserRole = UserRole.USER
):
    user = await authenticate_user(db, email, password)
    if user is None or user.role != role:
        return None
    if not user.is_active:
        return False

    access_token = await create_access_token({"sub": user.id})
    refresh_token = await create_refresh_token({"sub": user.id})

    token_record = UserRefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow()
        + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
    )
    await auth_repository.create_refresh_token_record(db, token_record)

    return AuthTokenResponse(
        access_token=access_token,
        user=AuthUserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            organization_id=user.organization_id,
        ),
    )


async def admin_login_service(db: Session, email: str, password: str):
    return await login_service(
        db=db, email=email, password=password, role=UserRole.ADMIN
    )


async def refresh_service(db: Session, refresh_token: str):
    if not refresh_token:
        return None
    try:
        payload = jwt.decode(
            refresh_token, settings.REFRESH_TOKEN_SECRET_KEY, algorithms=["HS256"]
        )
        user_id = payload.get("sub")
    except Exception:
        return None

    if not user_id:
        return False

    stored_token = await auth_repository.get_refresh_token(db, refresh_token)
    if not stored_token or stored_token.deleted_at is not None:
        return False

    if stored_token.expires_at and stored_token.expires_at <= datetime.utcnow():
        await auth_repository.delete_refresh_token(db, stored_token)
        return None

    user = await get_user_by_id(db, user_id)
    if not user:
        return None

    access_token = await create_access_token({"sub": user.id})
    await auth_repository.update_refresh_token_expiry(
        db,
        stored_token,
        datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
    )

    return AuthTokenResponse(
        access_token=access_token,
        user=AuthUserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            organization_id=user.organization_id,
        ),
    )


async def logout_service(db: Session, payload: LogoutRequest):
    token_record = await auth_repository.get_refresh_token(db, payload.refresh_token)
    if token_record:
        await auth_repository.delete_refresh_token(db, token_record)
    return True
