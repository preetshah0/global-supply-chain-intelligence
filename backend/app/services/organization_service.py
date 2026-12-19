from sqlalchemy.orm import Session

from backend.app.database.schemas.organization import (
    AdminOrganizationDetailResponse,
    AdminOrganizationListItem,
)
from backend.app.repositories import organization_repository


async def list_organizations_service(db: Session):
    users = await organization_repository.list_organizations_with_users(db)
    return [
        AdminOrganizationListItem(
            id=user.organization.id,
            name=user.name,
            email=user.email,
            company_name=user.organization.company_name,
            industry=user.organization.industry,
            is_active=user.is_active,
            created_at=user.organization.created_at,
        )
        for user in users
    ]


async def get_organization_detail_service(db: Session, org_id: str):
    user = await organization_repository.get_organization_with_user_by_id(db, org_id)
    if not user:
        return None
    return AdminOrganizationDetailResponse.model_validate(user)


async def toggle_organization_status_service(db: Session, org_id: str):
    user = await organization_repository.get_organization_with_user_by_id(db, org_id)
    if not user:
        return None
    updated_user = await organization_repository.toggle_user_active_status(db, user)
    return {"organization_id": org_id, "is_active": updated_user.is_active}
