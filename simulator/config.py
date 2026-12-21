import os

MQTT_HOST = os.getenv("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "senseguard")
MQTT_CLIENT_ID = os.getenv("MQTT_CLIENT_ID", "senseguard-simulator")

SIMULATION_INTERVAL = float(os.getenv("SIMULATION_INTERVAL", "5"))

if SIMULATION_INTERVAL <= 0:
    raise ValueError("SIMULATION_INTERVAL must be greater than zero.")