import random

from anomaly import Anomaly, AnomalyType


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

        self.anomaly = None


    # Provjera aktivne anomalije
    @property
    def has_anomaly(self) -> bool:

        return (
            self.anomaly is not None
            and not self.anomaly.finished
        )


    # Aktiviranje anomalije
    def activate_anomaly(
        self,
        anomaly_type: AnomalyType,
        duration: int = 5
    ):

        if anomaly_type == AnomalyType.SPIKE:
            duration = 1

        self.anomaly = Anomaly(
            anomaly_type,
            duration
        )


    # Generiranje normalne senzorske vrijednosti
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


    # Generiranje senzorskog ocitanja
    def get_reading(self) -> dict | None:

        value = self.generate_value()

        # Primjena aktivne anomalije
        if self.has_anomaly:

            value = self.anomaly.apply(
                value,
                self.min_value,
                self.max_value
            )

            if self.anomaly.finished:
                self.anomaly = None

        # Missing Data anomalija
        if value is None:
            return None

        return {
            "sensor_type": self.sensor_type,
            "value": value,
            "unit": self.unit
        }