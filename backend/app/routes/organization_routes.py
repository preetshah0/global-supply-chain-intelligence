from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.controllers.organization_controller import (
    get_organization_detail,
    list_organizations,
    toggle_organization_status,
)
from backend.app.database.database import get_db
from backend.app.utils.ApiResponse import not_found_response, success_response
from backend.app.utils.auth_utils import require_admin

router = APIRouter(
    prefix="/admin/organizations",
    tags=["Admin Organizations"],
    dependencies=[Depends(require_admin)],
)


@router.get("")
async def list_organizations_route(db: Session = Depends(get_db)):
    organizations = await list_organizations(db=db)
    return await success_response(
        message="Organizations fetched successfully", data=organizations
    )


@router.get("/{org_id}")
async def get_organization_detail_route(
    org_id: str,
    db: Session = Depends(get_db),
):
    organization = await get_organization_detail(db=db, org_id=org_id)
    if not organization:
        await not_found_response("Organization not found")
    return await success_response(
        message="Organization details fetched successfully", data=organization
    )


@router.patch("/{org_id}/toggle-status")
async def toggle_organization_status_route(
    org_id: str,
    db: Session = Depends(get_db),
):
    result = await toggle_organization_status(db=db, org_id=org_id)
    if not result:
        await not_found_response("Organization not found")
    return await success_response(
        message="Organization status updated successfully", data=result
    )
