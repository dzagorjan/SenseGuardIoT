from datetime import datetime, timezone

from sensor import Sensor


class Device:
    def __init__(
        self,
        device_id: str,
        name: str,
        device_type: str,
        sensors: list[Sensor]
    ):
        self.device_id = device_id
        self.name = name
        self.device_type = device_type
        self.sensors = sensors

    def generate_data(self) -> dict:

        readings = []

        for sensor in self.sensors:

            reading = sensor.get_reading()

            if reading is not None:
                readings.append(reading)

        return {
            "device_id": self.device_id,
            "device_name": self.name,
            "device_type": self.device_type,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "readings": readings
        }


def create_devices() -> list[Device]:
    return [
        Device(
            device_id="DEV-001",
            name="Elektromotor",
            device_type="electric_motor",
            sensors=[
                Sensor("temperature", "°C", 55, 75),
                Sensor("vibration", "mm/s", 1.5, 3.5),
                Sensor("power", "W", 1000, 1500)
            ]
        ),
        Device(
            device_id="DEV-002",
            name="Industrijska pumpa",
            device_type="industrial_pump",
            sensors=[
                Sensor("temperature", "°C", 40, 60),
                Sensor("vibration", "mm/s", 1, 3),
                Sensor("power", "W", 700, 1200)
            ]
        ),
        Device(
            device_id="DEV-003",
            name="Ventilator",
            device_type="industrial_fan",
            sensors=[
                Sensor("temperature", "°C", 30, 50),
                Sensor("vibration", "mm/s", 0.5, 2),
                Sensor("power", "W", 300, 600)
            ]
        ),
        Device(
            device_id="DEV-004",
            name="Kompresor",
            device_type="compressor",
            sensors=[
                Sensor("temperature", "°C", 65, 85),
                Sensor("vibration", "mm/s", 2, 4),
                Sensor("power", "W", 1500, 2500)
            ]
        ),
        Device(
            device_id="DEV-005",
            name="Transportna traka",
            device_type="conveyor",
            sensors=[
                Sensor("temperature", "°C", 35, 55),
                Sensor("vibration", "mm/s", 1, 2.5),
                Sensor("power", "W", 500, 1000)
            ]
        )
    ]