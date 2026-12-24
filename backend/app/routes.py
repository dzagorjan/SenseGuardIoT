from fastapi import APIRouter, Depends, HTTPException, Query

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Device, Sensor, Reading


router = APIRouter()


# Dohvat svih uređaja
@router.get("/devices", tags=["Devices"])
def get_devices(db: Session = Depends(get_db)):

    return db.scalars(
        select(Device).order_by(Device.id)
    ).all()


# Dohvat senzora pojedinog uređaja
@router.get("/devices/{device_id}/sensors", tags=["Sensors"])
def get_sensors(
    device_id: str,
    db: Session = Depends(get_db)
):

    if db.get(Device, device_id) is None:
        raise HTTPException(404, "Device not found")

    return db.scalars(
        select(Sensor).where(
            Sensor.device_id == device_id
        )
    ).all()


# Dohvat posljednjeg očitanja svakog senzora uređaja
@router.get("/devices/{device_id}/latest", tags=["Readings"])
def get_latest_readings(
    device_id: str,
    db: Session = Depends(get_db)
):

    if db.get(Device, device_id) is None:
        raise HTTPException(404, "Device not found")

    sensors = db.scalars(
        select(Sensor).where(
            Sensor.device_id == device_id
        )
    ).all()

    result = []

    for sensor in sensors:

        reading = db.scalar(
            select(Reading)
            .where(Reading.sensor_id == sensor.id)
            .order_by(Reading.timestamp.desc())
            .limit(1)
        )

        if reading:

            result.append({
                "sensor_id": sensor.id,
                "sensor_type": sensor.sensor_type,
                "value": reading.value,
                "unit": sensor.unit,
                "timestamp": reading.timestamp
            })

    return result


# Dohvat povijesti očitanja pojedinog senzora
@router.get("/sensors/{sensor_id}/readings", tags=["Readings"])
def get_readings(
    sensor_id: int,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):

    if db.get(Sensor, sensor_id) is None:
        raise HTTPException(404, "Sensor not found")

    readings = db.scalars(
        select(Reading)
        .where(Reading.sensor_id == sensor_id)
        .order_by(Reading.timestamp.desc())
        .limit(limit)
    ).all()

    # Kronološki poredak za prikaz na grafikonu
    return list(reversed(readings))