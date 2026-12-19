from sqlalchemy.orm import Session

from backend.app.services import organization_service


async def list_organizations(db: Session):
    return await organization_service.list_organizations_service(db)


async def get_organization_detail(db: Session, org_id: str):
    return await organization_service.get_organization_detail_service(db, org_id)


async def toggle_organization_status(db: Session, org_id: str):
    return await organization_service.toggle_organization_status_service(db, org_id)
