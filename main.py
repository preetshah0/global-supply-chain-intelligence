from backend.app.core.settings import Settings, get_settings, settings
from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from backend.app.routes.api import api_router
from backend.app.utils.ApiResponse import (
    http_exception_handler,
    validation_exception_handler,
)

app = FastAPI(
    title=settings.APP_NAME,
    debug=(settings.APP_ENV == "local" or settings.APP_DEBUG),
)


origins = [
 
    "http://localhost",
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Handles validation errors on incoming HTTP requests (body, query, path, headers)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
# Handles manual Pydantic ValidationError raised inside application code (e.g. model_validate)
app.add_exception_handler(ValidationError, validation_exception_handler)
# Handles FastAPI HTTPException (401, 403, 404, etc.) in consistent ApiResponse format
app.add_exception_handler(HTTPException, http_exception_handler)

app.include_router(api_router)


@app.get("/")
def root(settings: Settings = Depends(get_settings)):
    return {
        "app_name": settings.APP_NAME,
        "app_env": settings.APP_ENV,
        "app_debug": settings.APP_DEBUG,
        "message": f"{settings.APP_NAME} API is running!"
    }