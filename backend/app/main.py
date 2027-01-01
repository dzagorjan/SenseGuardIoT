import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import get_db
from app.mqtt_service import start_mqtt, stop_mqtt
from app.alert_service import start_monitor, stop_monitor
from app.routes import router

from app.websocket_service import router as websocket_router
from app.simulation_service import router as simulation_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    start_mqtt()
    start_monitor()

    try:

        yield

    finally:

        stop_monitor()
        stop_mqtt()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "REST API za nadzor IoT uredaja, "
        "senzorskih podataka i detekciju anomalija."
    ),
    lifespan=lifespan
)


app.include_router(router)

app.include_router(websocket_router)

app.include_router(simulation_router)


@app.get("/", tags=["System"])
def root():

    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):

    try:

        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:

        logger.exception(
            "Database health check failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )