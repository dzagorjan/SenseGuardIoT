import logging

import paho.mqtt.client as mqtt
from app.websocket_service import notify_update

from app.config import settings
from app.schemas import TelemetryData
from app.telemetry_service import save_telemetry


logger = logging.getLogger(__name__)


# Kreiranje MQTT klijenta
client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id=settings.mqtt_backend_client_id,
    protocol=mqtt.MQTTv311
)


# Poziva se nakon povezivanja s MQTT brokerom
def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:

        logger.info("Backend connected to MQTT broker.")

        client.subscribe(
            settings.mqtt_telemetry_topic,
            qos=1
        )

        logger.info(
            "Subscribed to topic: %s",
            settings.mqtt_telemetry_topic
        )

    else:
        logger.error(
            "MQTT connection failed: %s",
            reason_code
        )


# Poziva se nakon primitka MQTT poruke
def on_message(client, userdata, message):

    try:

        # Validacija JSON poruke
        data = TelemetryData.model_validate_json(
            message.payload
        )

        # Pohrana u PostgreSQL
        save_telemetry(data)
        notify_update()

        logger.info(
            "Processed telemetry for %s (%s readings)",
            data.device_id,
            len(data.readings)
        )

    except Exception:

        logger.exception(
            "Failed to process MQTT message."
        )


# Pokretanje MQTT subscribera
def start_mqtt():

    client.on_connect = on_connect
    client.on_message = on_message

    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30
    )

    client.connect_async(
        settings.mqtt_host,
        settings.mqtt_port,
        keepalive=60
    )

    client.loop_start()


# Zaustavljanje MQTT subscribera
def stop_mqtt():

    client.disconnect()
    client.loop_stop()