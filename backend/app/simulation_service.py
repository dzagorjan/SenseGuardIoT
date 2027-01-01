import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Device, Sensor
from app.mqtt_service import client

import paho.mqtt.client as mqtt

router = APIRouter(
    prefix="/simulation",
    tags=["Simulation"]
)


class SimulationRequest(BaseModel):
    device_id: str = Field(min_length=1, max_length=50)

    sensor_type: Literal[
        "temperature",
        "vibration",
        "power"
    ]

    anomaly_type: Literal[
        "spike",
        "drift",
        "flatline",
        "noise",
        "missing_data",
        "level_shift"
    ]

    duration: int = Field(default=6, ge=1, le=60)


@router.post("/activate", status_code=202)
def activate_anomaly(
    request: SimulationRequest,
    db: Session = Depends(get_db)
):
    # Provjera uredaja
    device = db.get(Device, request.device_id)

    if device is None:
        raise HTTPException(404, "Device not found")

    # Provjera senzora
    sensor = db.scalar(
        select(Sensor).where(
            Sensor.device_id == request.device_id,
            Sensor.sensor_type == request.sensor_type
        )
    )

    if sensor is None:
        raise HTTPException(404, "Sensor not found")

    # Provjera MQTT veze
    if not client.is_connected():
        raise HTTPException(503, "MQTT broker unavailable")

    duration = (
        1 if request.anomaly_type == "spike"
        else request.duration
    )

    command = {
        "action": "activate_anomaly",
        "device_id": request.device_id,
        "sensor_type": request.sensor_type,
        "anomaly_type": request.anomaly_type,
        "duration": duration
    }

    result = client.publish(
        settings.mqtt_command_topic,
        json.dumps(command),
        qos=1,
        retain=False
    )

    if result.rc != mqtt.MQTT_ERR_SUCCESS:
        raise HTTPException(503, "MQTT publish failed")

    try:
        result.wait_for_publish(timeout=3)
    except RuntimeError as error:
        raise HTTPException(
            503, "MQTT publish failed"
        ) from error

    if not result.is_published():
        raise HTTPException(
            503, "MQTT confirmation timeout"
        )

    return {
        "status": "published",
        "message": "Simulation command published",
        "command": command
    }