from backend.app.core.settings import Settings, get_settings, settings
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.database.database import init_db

init_db()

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

@app.get("/")
def root(settings: Settings = Depends(get_settings)):
    return {
        "app_name": settings.APP_NAME,
        "app_env": settings.APP_ENV,
        "app_debug": settings.APP_DEBUG,
        "message": f"{settings.APP_NAME} API is running!"
    }