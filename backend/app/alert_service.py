import logging

from datetime import datetime, timezone
from threading import Event, Thread

from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from app.database import SessionLocal
from app.models import Alert, Sensor, Reading
from app.anomaly_detector import detect_missing_data


logger = logging.getLogger(__name__)

MONITOR_INTERVAL = 5

monitor_stop_event = Event()
monitor_thread = None


# Kreiranje upozorenja
def save_alert(
    db,
    sensor_id,
    anomaly,
    value,
    timestamp
):

    # Provjera postoji li aktivno upozorenje istog tipa
    existing = db.scalar(
        select(Alert.id)
        .where(
            Alert.sensor_id == sensor_id,
            Alert.anomaly_type == anomaly["anomaly_type"],
            Alert.is_resolved.is_(False)
        )
        .limit(1)
    )

    if existing is not None:
        return False

    statement = insert(Alert).values(
        sensor_id=sensor_id,
        anomaly_type=anomaly["anomaly_type"],
        severity=anomaly["severity"],
        message=anomaly["message"],
        value=value,
        timestamp=timestamp,
        is_resolved=False
    )

    statement = statement.on_conflict_do_nothing(
        constraint="uq_alert_sensor_type_timestamp"
    )

    result = db.execute(statement)

    if result.rowcount == 0:
        return False

    logger.warning(
        "Anomaly detected: sensor=%s | type=%s | severity=%s",
        sensor_id,
        anomaly["anomaly_type"],
        anomaly["severity"]
    )

    return True


# Provjera nedostajucih senzorskih podataka
def check_missing_data():

    now = datetime.now(timezone.utc)

    with SessionLocal.begin() as db:

        statement = (
            select(
                Sensor.id,
                func.max(Reading.timestamp)
            )
            .outerjoin(
                Reading,
                Reading.sensor_id == Sensor.id
            )
            .group_by(Sensor.id)
        )

        sensors = db.execute(statement).all()

        for sensor_id, last_timestamp in sensors:

            if last_timestamp is None:
                continue

            anomaly = detect_missing_data(
                last_timestamp,
                now
            )

            if anomaly is not None:

                save_alert(
                    db=db,
                    sensor_id=sensor_id,
                    anomaly=anomaly,
                    value=None,
                    timestamp=now
                )


# Periodicka provjera senzora
def monitor_loop():

    logger.info("Missing data monitor started.")

    while not monitor_stop_event.wait(MONITOR_INTERVAL):

        try:

            check_missing_data()

        except Exception:

            logger.exception(
                "Missing data monitoring failed."
            )

    logger.info("Missing data monitor stopped.")


# Pokretanje monitora
def start_monitor():

    global monitor_thread

    if monitor_thread and monitor_thread.is_alive():
        return

    monitor_stop_event.clear()

    monitor_thread = Thread(
        target=monitor_loop,
        daemon=True,
        name="missing-data-monitor"
    )

    monitor_thread.start()


# Zaustavljanje monitora
def stop_monitor():

    monitor_stop_event.set()

    if monitor_thread is not None:
        monitor_thread.join(timeout=10)