# Normalni rasponi senzorskih vrijednosti
SENSOR_LIMITS = {

    "electric_motor": {
        "temperature": (55, 75),
        "vibration": (1.5, 3.5),
        "power": (1000, 1500)
    },

    "industrial_pump": {
        "temperature": (40, 60),
        "vibration": (1.0, 3.0),
        "power": (700, 1200)
    },

    "industrial_fan": {
        "temperature": (30, 50),
        "vibration": (0.5, 2.0),
        "power": (300, 600)
    },

    "compressor": {
        "temperature": (65, 85),
        "vibration": (2.0, 4.0),
        "power": (1500, 2500)
    },

    "conveyor": {
        "temperature": (35, 55),
        "vibration": (1.0, 2.5),
        "power": (500, 1000)
    }
}


# Parametri detekcije anomalija
SPIKE_FACTOR = 0.5
DRIFT_FACTOR = 0.5
FLATLINE_WINDOW = 5
NOISE_FACTOR = 0.8
NOISE_WINDOW = 5
LEVEL_SHIFT_FACTOR = 0.5
LEVEL_SHIFT_WINDOW = 3
MISSING_DATA_TIMEOUT = 15


# Dohvat granicnih vrijednosti senzora
def get_sensor_limits(
    device_type: str,
    sensor_type: str
) -> tuple[float, float] | None:

    return SENSOR_LIMITS.get(
        device_type, {}
    ).get(sensor_type)