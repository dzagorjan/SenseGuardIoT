from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.database import SessionLocal
from app.models import Device, Sensor, Reading
from app.schemas import TelemetryData

from app.anomaly_detector import detect_anomalies
from app.alert_service import save_alert


HISTORY_LIMIT = 10


def save_telemetry(data: TelemetryData):

    # Otvaranje sesije i transakcije
    with SessionLocal.begin() as db:

        # Provjera postoji li uredaj
        device = db.get(Device, data.device_id)

        # Registracija novog uredaja
        if device is None:

            device = Device(
                id=data.device_id,
                name=data.device_name,
                device_type=data.device_type
            )

            db.add(device)
            db.flush()

        # Obrada svih senzorskih ocitanja
        for reading in data.readings:

            # Pronalazak senzora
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

                raise ValueError(
                    "Unexpected sensor unit."
                )

            # Pohrana senzorskog ocitanja
            statement = insert(Reading).values(
                sensor_id=sensor.id,
                value=reading.value,
                timestamp=data.timestamp
            )

            statement = statement.on_conflict_do_nothing(
                index_elements=[
                    "sensor_id",
                    "timestamp"
                ]
            )

            result = db.execute(statement)

            # Preskakanje dupliciranih ocitanja
            if result.rowcount == 0:
                continue

            # Dohvat prethodnih senzorskih vrijednosti
            history_statement = (
                select(Reading.value)
                .where(
                    Reading.sensor_id == sensor.id,
                    Reading.timestamp < data.timestamp
                )
                .order_by(Reading.timestamp.desc())
                .limit(HISTORY_LIMIT)
            )

            history = db.scalars(
                history_statement
            ).all()

            # Redoslijed od najstarijeg prema najnovijem
            history = list(reversed(history))

            # Detekcija anomalija
            anomalies = detect_anomalies(
                device_type=device.device_type,
                sensor_type=sensor.sensor_type,
                value=reading.value,
                history=history
            )

            # Pohrana detektiranih anomalija
            for anomaly in anomalies:

                save_alert(
                    db=db,
                    sensor_id=sensor.id,
                    anomaly=anomaly,
                    value=reading.value,
                    timestamp=data.timestamp
                )