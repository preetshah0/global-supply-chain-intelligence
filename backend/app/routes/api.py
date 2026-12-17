from fastapi import APIRouter

from backend.app.routes.auth_routes import router as auth_router
from backend.app.routes.organization_routes import router as organization_router
from backend.app.routes.profile_routes import router as profile_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(profile_router)
api_router.include_router(organization_router)
