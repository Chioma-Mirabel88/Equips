from fastapi import FastAPI

from app.core.config import settings
from app.api.routes.health import router as health_router
from app.modules.equipment.routes import router as equipment_router
from app.modules.maintenance.routes import (
    router as maintenance_router,
    scheduling_router as maintenance_scheduling_router,
)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Healthcare equipment lifecycle and intelligence platform.",
)

app.include_router(
    health_router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    equipment_router,
    prefix=f"{settings.API_PREFIX}/equipment",
    tags=["Equipment"],
)


app.include_router(
    maintenance_scheduling_router,
    prefix=settings.API_PREFIX,
    tags=["Maintenance Scheduling"],
)

app.include_router(
    maintenance_router,
    prefix=settings.API_PREFIX,
    tags=["Maintenance"],
)

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to Equips by Medieshub",
        "version": settings.APP_VERSION,
        "status": "running",
    }
