import json
import logging

from threading import Event

import paho.mqtt.client as mqtt

from config import (
    MQTT_HOST,
    MQTT_PORT,
    MQTT_CLIENT_ID,
    MQTT_COMMAND_TOPIC
)


logger = logging.getLogger(__name__)


class MQTTClient:

    def __init__(self, command_handler=None):

        self.connected = Event()
        self.command_handler = command_handler

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=MQTT_CLIENT_ID,
            protocol=mqtt.MQTTv311
        )

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message

        self.client.reconnect_delay_set(
            min_delay=1,
            max_delay=30
        )


    def on_connect(
        self, client, userdata, flags,
        reason_code, properties
    ):

        if reason_code == 0:

            self.connected.set()

            logger.info("Connected to MQTT broker.")

            client.subscribe(
                MQTT_COMMAND_TOPIC,
                qos=1
            )

            logger.info(
                "Subscribed to command topic: %s",
                MQTT_COMMAND_TOPIC
            )

        else:

            self.connected.clear()

            logger.error(
                "MQTT connection failed: %s",
                reason_code
            )


    def on_disconnect(
        self, client, userdata, disconnect_flags,
        reason_code, properties
    ):

        self.connected.clear()

        if reason_code == 0:
            logger.info("Disconnected from MQTT broker.")
        else:
            logger.warning(
                "MQTT connection lost: %s",
                reason_code
            )


    # Primanje upravljackih naredbi
    def on_message(self, client, userdata, message):

        try:

            command = json.loads(
                message.payload.decode("utf-8")
            )

            if self.command_handler:
                self.command_handler(command)

        except Exception:

            logger.exception(
                "Failed to process simulator command."
            )


    def connect(self):

        logger.info(
            "Connecting to MQTT broker at %s:%s",
            MQTT_HOST,
            MQTT_PORT
        )

        self.client.connect_async(
            MQTT_HOST,
            MQTT_PORT,
            keepalive=60
        )

        self.client.loop_start()


    def publish(self, topic: str, data: dict) -> bool:

        if not self.connected.is_set():

            logger.warning(
                "MQTT broker unavailable. Message skipped."
            )

            return False

        payload = json.dumps(
            data,
            ensure_ascii=False
        )

        result = self.client.publish(
            topic,
            payload,
            qos=1,
            retain=False
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:

            logger.info(
                "Message queued for publishing to %s",
                topic
            )

            return True

        logger.error(
            "Failed to publish message. Error code: %s",
            result.rc
        )

        return False


    def disconnect(self):

        self.client.disconnect()
        self.client.loop_stop()