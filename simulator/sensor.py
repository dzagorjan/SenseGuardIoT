import random


class Sensor:
    def __init__(
        self,
        sensor_type: str,
        unit: str,
        min_value: float,
        max_value: float
    ):
        self.sensor_type = sensor_type
        self.unit = unit
        self.min_value = min_value
        self.max_value = max_value

        self.current_value = random.uniform(
            min_value,
            max_value
        )

    def generate_value(self) -> float:
        value_range = self.max_value - self.min_value

        variation = random.uniform(
            -value_range * 0.05,
            value_range * 0.05
        )

        self.current_value += variation

        self.current_value = max(
            self.min_value,
            min(self.current_value, self.max_value)
        )

        return round(self.current_value, 2)

    def get_reading(self) -> dict:
        return {
            "sensor_type": self.sensor_type,
            "value": self.generate_value(),
            "unit": self.unit
        }