import random

from enum import Enum


# Podrzani tipovi anomalija
class AnomalyType(str, Enum):

    SPIKE = "spike"
    DRIFT = "drift"
    FLATLINE = "flatline"
    NOISE = "noise"
    MISSING_DATA = "missing_data"
    LEVEL_SHIFT = "level_shift"


# Simulacija anomalije pojedinog senzora
class Anomaly:

    def __init__(
        self,
        anomaly_type: AnomalyType,
        duration: int = 5
    ):

        if duration < 1:
            raise ValueError("Duration must be positive.")

        self.anomaly_type = AnomalyType(anomaly_type)
        self.duration = duration
        self.step = 0
        self.initial_value = None


    # Provjera je li anomalija zavrsila
    @property
    def finished(self) -> bool:

        return self.step >= self.duration


    # Primjena anomalije na senzorsku vrijednost
    def apply(
        self,
        value: float,
        min_value: float,
        max_value: float
    ) -> float | None:

        if self.finished:
            return value

        value_range = max_value - min_value

        if self.initial_value is None:
            self.initial_value = value

        self.step += 1

        # Nagli skok vrijednosti
        if self.anomaly_type == AnomalyType.SPIKE:

            result = max_value + value_range * 0.8

        # Postupno povecavanje vrijednosti
        elif self.anomaly_type == AnomalyType.DRIFT:

            result = (
                self.initial_value
                + value_range * 0.2 * self.step
            )

        # Konstantna vrijednost
        elif self.anomaly_type == AnomalyType.FLATLINE:

            result = self.initial_value

        # Izrazene oscilacije
        elif self.anomaly_type == AnomalyType.NOISE:

            result = value + random.uniform(
                -value_range,
                value_range
            )

        # Izostanak ocitanja
        elif self.anomaly_type == AnomalyType.MISSING_DATA:

            return None

        # Pomak na novu razinu
        elif self.anomaly_type == AnomalyType.LEVEL_SHIFT:

            result = (
                self.initial_value
                + value_range * 0.8
            )

        else:

            result = value

        return round(result, 2)