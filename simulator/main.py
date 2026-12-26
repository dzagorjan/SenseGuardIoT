import logging
import random
import signal

from threading import Event
from queue import Queue, Empty

from config import (
    MQTT_TOPIC_PREFIX,
    SIMULATION_INTERVAL,
    AUTO_ANOMALIES,
    ANOMALY_PROBABILITY
)

from anomaly import AnomalyType
from device import create_devices
from mqtt_client import MQTTClient


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

stop_event = Event()

command_queue = Queue()


def handle_shutdown(signum, frame):

    logger.info("Shutdown signal received.")
    stop_event.set()


# Aktiviranje anomalije na odabranom senzoru
def activate_anomaly(
    devices,
    device_id,
    sensor_type,
    anomaly_type,
    duration=5
):

    for device in devices:

        if device.device_id != device_id:
            continue

        for sensor in device.sensors:

            if sensor.sensor_type != sensor_type:
                continue

            sensor.activate_anomaly(
                anomaly_type,
                duration
            )

            logger.warning(
                "Anomaly activated: %s | %s | %s | %s cycles",
                device_id,
                sensor_type,
                anomaly_type.value,
                sensor.anomaly.duration
            )

            return

    raise ValueError("Device or sensor not found.")


# Obrada rucnih naredbi
def process_commands(devices):

    while True:

        try:
            command = command_queue.get_nowait()

        except Empty:
            break

        try:

            if command["action"] != "activate_anomaly":
                raise ValueError("Unknown command.")

            anomaly_type = AnomalyType(
                command["anomaly_type"]
            )

            duration = command.get("duration", 5)

            if type(duration) is not int:
                raise ValueError("Duration must be an integer.")

            if not 1 <= duration <= 60:
                raise ValueError(
                    "Duration must be between 1 and 60."
                )

            activate_anomaly(
                devices,
                command["device_id"],
                command["sensor_type"],
                anomaly_type,
                duration
            )

        except Exception:

            logger.exception(
                "Invalid simulator command."
            )


# Automatsko generiranje anomalija
def generate_random_anomaly(devices):

    if not AUTO_ANOMALIES:
        return

    if random.random() >= ANOMALY_PROBABILITY:
        return

    # Odabir senzora bez aktivne anomalije
    available = [
        (device, sensor)
        for device in devices
        for sensor in device.sensors
        if not sensor.has_anomaly
    ]

    if not available:
        return

    device, sensor = random.choice(available)

    anomaly_type = random.choice(
        list(AnomalyType)
    )

    duration = random.randint(3, 8)

    activate_anomaly(
        devices,
        device.device_id,
        sensor.sensor_type,
        anomaly_type,
        duration
    )


def main():

    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    logger.info("Starting SenseGuard IoT Simulator")

    devices = create_devices()

    mqtt_client = MQTTClient(
        command_handler=command_queue.put
    )

    logger.info(
        "Initialized %s virtual devices.",
        len(devices)
    )

    logger.info(
        "Initialized %s virtual sensors.",
        sum(len(device.sensors) for device in devices)
    )

    logger.info(
        "Simulation interval: %s seconds",
        SIMULATION_INTERVAL
    )

    logger.info(
        "Automatic anomalies: %s",
        AUTO_ANOMALIES
    )

    mqtt_client.connect()

    try:

        while not stop_event.is_set():

            if not mqtt_client.connected.wait(timeout=1):
                continue

            # Obrada rucnih naredbi
            process_commands(devices)

            # Automatska aktivacija anomalija
            generate_random_anomaly(devices)

            for device in devices:

                if stop_event.is_set():
                    break

                data = device.generate_data()

                # Preskakanje prazne telemetrije
                if not data["readings"]:
                    continue

                topic = (
                    f"{MQTT_TOPIC_PREFIX}/devices/"
                    f"{device.device_id}/telemetry"
                )

                mqtt_client.publish(topic, data)

            stop_event.wait(SIMULATION_INTERVAL)

    finally:

        mqtt_client.disconnect()

        logger.info("SenseGuard IoT Simulator stopped.")


if __name__ == "__main__":
    main()