import os

#MQTT kofiguracija
MQTT_HOST = os.getenv("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "senseguard")
MQTT_CLIENT_ID = os.getenv("MQTT_CLIENT_ID", "senseguard-simulator")

#Konfiguracija simulatora
SIMULATION_INTERVAL = float(os.getenv("SIMULATION_INTERVAL", "5"))


# Konfiguracija anomalija
AUTO_ANOMALIES = (
    os.getenv("AUTO_ANOMALIES", "true").lower() == "true"
)

ANOMALY_PROBABILITY = float(
    os.getenv("ANOMALY_PROBABILITY", "0.05")
)


# MQTT topic za upravljanje simulatorom
MQTT_COMMAND_TOPIC = (
    f"{MQTT_TOPIC_PREFIX}/simulator/commands"
)

#Validacija konfiguracije
if SIMULATION_INTERVAL <= 0:
    raise ValueError("SIMULATION_INTERVAL must be greater than zero.")

if not 0 <= ANOMALY_PROBABILITY <= 1:
    raise ValueError("Invalid anomaly probability.")