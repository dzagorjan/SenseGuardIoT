from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Device, Sensor, Reading, Alert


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


# Pretvaranje upozorenja u JSON strukturu
def serialize_alert(alert, sensor, device):

    return {
        "id": alert.id,
        "device_id": device.id,
        "device_name": device.name,
        "device_type": device.device_type,
        "sensor_id": sensor.id,
        "sensor_type": sensor.sensor_type,
        "unit": sensor.unit,
        "anomaly_type": alert.anomaly_type,
        "severity": alert.severity,
        "message": alert.message,
        "value": alert.value,
        "timestamp": alert.timestamp,
        "created_at": alert.created_at,
        "is_resolved": alert.is_resolved,
        "resolved_at": alert.resolved_at
    }


@router.get("/alerts", tags=["Alerts"])
def get_alerts(
    device_id: str | None = None,
    anomaly_type: str | None = None,
    severity: Literal["warning", "critical"] | None = None,
    is_resolved: bool | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):

    statement = (
        select(Alert, Sensor, Device)
        .join(Sensor, Alert.sensor_id == Sensor.id)
        .join(Device, Sensor.device_id == Device.id)
    )

    if device_id is not None:
        statement = statement.where(
            Device.id == device_id
        )

    if anomaly_type is not None:
        statement = statement.where(
            Alert.anomaly_type == anomaly_type
        )

    if severity is not None:
        statement = statement.where(
            Alert.severity == severity
        )

    if is_resolved is not None:
        statement = statement.where(
            Alert.is_resolved == is_resolved
        )

    statement = (
        statement
        .order_by(Alert.timestamp.desc(), Alert.id.desc())
        .limit(limit)
    )

    results = db.execute(statement).all()

    return [
        serialize_alert(alert, sensor, device)
        for alert, sensor, device in results
    ]


# Statistika upozorenja
@router.get("/alerts/summary", tags=["Alerts"])
def get_alert_summary(
    db: Session = Depends(get_db)
):

    total = db.scalar(
        select(func.count(Alert.id))
    )

    active = db.scalar(
        select(func.count(Alert.id))
        .where(Alert.is_resolved.is_(False))
    )

    critical = db.scalar(
        select(func.count(Alert.id))
        .where(
            Alert.severity == "critical",
            Alert.is_resolved.is_(False)
        )
    )

    warning = db.scalar(
        select(func.count(Alert.id))
        .where(
            Alert.severity == "warning",
            Alert.is_resolved.is_(False)
        )
    )

    results = db.execute(
        select(
            Alert.anomaly_type,
            func.count(Alert.id)
        )
        .group_by(Alert.anomaly_type)
    ).all()

    return {
        "total": total,
        "active": active,
        "resolved": total - active,
        "critical": critical,
        "warning": warning,
        "by_type": {
            anomaly_type: count
            for anomaly_type, count in results
        }
    }


# Dohvat pojedinog upozorenja
@router.get("/alerts/{alert_id}", tags=["Alerts"])
def get_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):

    statement = (
        select(Alert, Sensor, Device)
        .join(Sensor, Alert.sensor_id == Sensor.id)
        .join(Device, Sensor.device_id == Device.id)
        .where(Alert.id == alert_id)
    )

    result = db.execute(statement).first()

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    alert, sensor, device = result

    return serialize_alert(
        alert,
        sensor,
        device
    )


# Zatvaranje upozorenja
@router.patch("/alerts/{alert_id}/resolve", tags=["Alerts"]
)
def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):

    alert = db.get(Alert, alert_id)

    if alert is None:

        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    if not alert.is_resolved:

        alert.is_resolved = True

        alert.resolved_at = datetime.now(
            timezone.utc
        )

        db.commit()
        db.refresh(alert)

    return {
        "id": alert.id,
        "is_resolved": alert.is_resolved,
        "resolved_at": alert.resolved_at
    }