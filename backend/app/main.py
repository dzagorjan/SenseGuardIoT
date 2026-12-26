import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import get_db
from app.mqtt_service import start_mqtt, stop_mqtt
from app.routes import router


# Konfiguracija logova
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# Upravljanje životnim ciklusom aplikacije
@asynccontextmanager
async def lifespan(app: FastAPI):

    start_mqtt()

    try:
        yield

    finally:
        stop_mqtt()


# Kreiranje FastAPI aplikacije
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "REST API za nadzor IoT uredaja "
        "i senzorskih podataka."
    ),
    lifespan=lifespan
)


# Registracija REST API endpointa
app.include_router(router)


# Osnovni endpoint
@app.get("/", tags=["System"])
def root():

    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


# Provjera dostupnosti baze podataka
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