from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.database import SessionLocal
from app.models import Device, Sensor, Reading
from app.schemas import TelemetryData


def save_telemetry(data: TelemetryData):

    # Otvaranje sesije i automatsko upravljanje transakcijom
    with SessionLocal.begin() as db:

        # Registracija uređaja ako još ne postoji
        device = db.get(Device, data.device_id)

        if device is None:

            device = Device(
                id=data.device_id,
                name=data.device_name,
                device_type=data.device_type
            )

            db.add(device)
            db.flush()

        # Obrada svih senzorskih očitanja
        for reading in data.readings:

            # Pronalazak postojećeg senzora
            sensor = db.scalar(
                select(Sensor).where(
                    Sensor.device_id == data.device_id,
                    Sensor.sensor_type == reading.sensor_type
                )
            )

            # Registracija novog senzora
            if sensor is None:

                sensor = Sensor(
                    device_id=data.device_id,
                    sensor_type=reading.sensor_type,
                    unit=reading.unit
                )

                db.add(sensor)
                db.flush()

            elif sensor.unit != reading.unit:
                raise ValueError("Unexpected sensor unit.")

            # Pohrana senzorskog očitanja
            statement = insert(Reading).values(
                sensor_id=sensor.id,
                value=reading.value,
                timestamp=data.timestamp
            )

            # Ignoriranje dupliciranih MQTT očitanja
            statement = statement.on_conflict_do_nothing(
                index_elements=["sensor_id", "timestamp"]
            )

            db.execute(statement)