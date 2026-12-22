import logging
import signal
from threading import Event

from config import (
    MQTT_TOPIC_PREFIX,
    SIMULATION_INTERVAL
)

from device import create_devices
from mqtt_client import MQTTClient


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

stop_event = Event()


def handle_shutdown(signum, frame):
    logger.info("Shutdown signal received.")
    stop_event.set()


def main():
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    logger.info("Starting SenseGuard IoT Simulator")

    devices = create_devices()
    mqtt_client = MQTTClient()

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

    mqtt_client.connect()

    try:
        while not stop_event.is_set():

            if not mqtt_client.connected.wait(timeout=1):
                continue

            for device in devices:
                if stop_event.is_set():
                    break

                data = device.generate_data()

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

    