from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    AwareDatetime,
    FiniteFloat
)


# Model pojedinacnog senzorskog ocitanja
class SensorReading(BaseModel):

    sensor_type: Literal[
        "temperature",
        "vibration",
        "power"
    ]

    value: FiniteFloat
    unit: str = Field(min_length=1, max_length=20)


# Model MQTT telemetrijske poruke
class TelemetryData(BaseModel):

    device_id: str = Field(min_length=1, max_length=50)
    device_name: str = Field(min_length=1, max_length=100)
    device_type: str = Field(min_length=1, max_length=50)

    timestamp: AwareDatetime

    readings: list[SensorReading] = Field(min_length=1)