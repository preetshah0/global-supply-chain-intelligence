from datetime import datetime, timedelta
from backend.app.models.user_refresh_token import UserRefreshToken
from backend.app.models.organization import Organization
from backend.app.utils.auth_utils import hash_password, authenticate_user
from backend.app.database.schemas.organization import OrganizationCreate
from backend.app.database.schemas.user import (
    AuthTokenResponse,
    AuthUserResponse,
    LoginRequest,
    LogoutRequest,
    UserCreate,
)

from backend.app.utils.auth_utils import (
    create_access_token,
    create_refresh_token,
    get_user_by_id,
    hash_password,
    
)
from backend.app.models.user import User
from backend.app.enum.UserRole import UserRole
from sqlalchemy.orm import Session
import jwt
from backend.app.core.settings import settings
from backend.app.utils.auth_utils import create_access_token, create_refresh_token

async def register(db: Session, payload: UserCreate, org_payload: OrganizationCreate):
        existing_email = db.query(User).filter(User.email == payload.email).first()
        if existing_email:
            return None

        if payload.phone_number:
            existing_phone = (
                db.query(User)
                .filter(User.phone_number == payload.phone_number)
                .first()
            )
            if existing_phone:
                return None

        organization = Organization(
            company_name=org_payload.company_name,
            industry=org_payload.industry,
            country=org_payload.country,
            state=org_payload.state,
            city=org_payload.city,
            postal_code=org_payload.postal_code,
            currency=org_payload.currency,
        )

        if not organization.id:
            return None
        db.add(organization)
        db.flush()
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

        if not user.id:
            db.rollback()
            return None

        db.add(user)
        db.flush()


        access_token = await create_access_token({"sub": user.id})
        refresh_token = await create_refresh_token({"sub": user.id})
        if not access_token or not refresh_token:
            db.rollback()
            return None

        refresh = UserRefreshToken(
            user_id=user.id,
            token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
        )
        db.add(refresh)
        db.commit()
        db.refresh(user)

        response_data = AuthTokenResponse(
            access_token=access_token,
            user=AuthUserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                role=user.role,
                organization_id=user.organization_id,
            ),
        )
        return response_data



    

async def login(db: Session, email: str, password: str, role: UserRole = UserRole.USER):
    user = await authenticate_user(db, email, password)
    if user is None or user.role != role:
        return None

    access_token = await create_access_token({"sub": user.id})
    refresh_token = await create_refresh_token({"sub": user.id})

    data = UserRefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
    )
    db.add(data)
    db.commit()
    db.refresh(data)

    response_data = AuthTokenResponse(
        access_token=access_token,
        user=AuthUserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            organization_id=user.organization_id,
        ),
    )
    return response_data


async def admin_login(db: Session, email: str, password: str):
    return await login(db=db, email=email, password=password, role=UserRole.ADMIN)
    
async def refresh(db: Session, refresh_token: str):
    if not refresh_token:
        return None
    try:
        secret_key = settings.REFRESH_TOKEN_SECRET_KEY
        payload = jwt.decode(refresh_token, secret_key, algorithms=["HS256"])
        user_id = payload.get("sub")
    except Exception:
        return None


    if not user_id:
        return False

    stored_token = db.query(UserRefreshToken).filter(UserRefreshToken.token == refresh_token).first()
    if not stored_token or stored_token.deleted_at is not None:
        return False

    if stored_token.expires_at and stored_token.expires_at <= datetime.utcnow():
        db.delete(stored_token)
        db.commit()
        return None

    user = await get_user_by_id(db, user_id)
    if not user:
       return None

    access_token = await create_access_token({"sub": user.id})

    stored_token.expires_at = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    db.commit()

    response_data =  AuthTokenResponse(
        access_token=access_token,
        
        user=AuthUserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role,
            organization_id=user.organization_id,
        ),
    )
    return response_data

async def logout(db: Session, payload: LogoutRequest):
    token_record = (
        db.query(UserRefreshToken)
        .filter(UserRefreshToken.token == payload.refresh_token)
        .first()
    )
    if token_record:
        db.delete(token_record)
        db.commit()

    return True
