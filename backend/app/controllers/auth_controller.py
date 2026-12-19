from sqlalchemy.orm import Session

from backend.app.database.schemas.organization import OrganizationCreate
from backend.app.database.schemas.user import LogoutRequest, UserCreate
from backend.app.enum.UserRole import UserRole
from backend.app.services import auth_service


async def register(db: Session, payload: UserCreate, org_payload: OrganizationCreate):
    return await auth_service.register_service(db, payload, org_payload)


async def login(db: Session, email: str, password: str, role: UserRole = UserRole.USER):
    return await auth_service.login_service(db, email, password, role)


async def admin_login(db: Session, email: str, password: str):
    return await auth_service.admin_login_service(db, email, password)


async def refresh(db: Session, refresh_token: str):
    return await auth_service.refresh_service(db, refresh_token)


async def logout(db: Session, payload: LogoutRequest):
    return await auth_service.logout_service(db, payload)
