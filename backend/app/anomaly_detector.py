from datetime import datetime
from statistics import mean

from app.anomaly_rules import (
    get_sensor_limits,
    SPIKE_FACTOR,
    DRIFT_FACTOR,
    FLATLINE_WINDOW,
    NOISE_FACTOR,
    NOISE_WINDOW,
    LEVEL_SHIFT_FACTOR,
    LEVEL_SHIFT_WINDOW,
    MISSING_DATA_TIMEOUT
)


# Kreiranje rezultata detekcije
def create_alert(
    anomaly_type: str,
    severity: str,
    message: str
) -> dict:

    return {
        "anomaly_type": anomaly_type,
        "severity": severity,
        "message": message
    }


# Detekcija anomalija senzorskih vrijednosti
def detect_anomalies(
    device_type: str,
    sensor_type: str,
    value: float,
    history: list[float]
) -> list[dict]:

    alerts = []

    limits = get_sensor_limits(
        device_type,
        sensor_type
    )

    if limits is None:
        return alerts

    min_value, max_value = limits
    value_range = max_value - min_value

    # Povijest od najstarijeg prema najnovijem
    values = history + [value]


    # 1. THRESHOLD
    if value < min_value or value > max_value:

        alerts.append(create_alert(
            "threshold",
            "critical",
            f"Value {value} outside normal range "
            f"[{min_value}, {max_value}]."
        ))


    # 2. SPIKE
    if history:

        difference = abs(value - history[-1])

        if difference > value_range * SPIKE_FACTOR:

            alerts.append(create_alert(
                "spike",
                "warning",
                f"Sudden value change: {difference:.2f}."
            ))


    # 3. DRIFT
    if len(values) >= 5:

        window = values[-5:]

        differences = [
            window[i] - window[i - 1]
            for i in range(1, len(window))
        ]

        increasing = all(d > 0 for d in differences)
        decreasing = all(d < 0 for d in differences)

        total_change = abs(window[-1] - window[0])

        if (
            (increasing or decreasing)
            and total_change > value_range * DRIFT_FACTOR
            and max(abs(d) for d in differences)
                <= value_range * SPIKE_FACTOR
        ):

            alerts.append(create_alert(
                "drift",
                "warning",
                f"Gradual value change: {total_change:.2f}."
            ))


    # 4. FLATLINE
    if len(values) >= FLATLINE_WINDOW:

        window = values[-FLATLINE_WINDOW:]

        if max(window) == min(window):

            alerts.append(create_alert(
                "flatline",
                "warning",
                f"Identical values in "
                f"{FLATLINE_WINDOW} consecutive readings."
            ))


    # 5. NOISE
    if len(values) >= NOISE_WINDOW:

        window = values[-NOISE_WINDOW:]

        differences = [
            window[i] - window[i - 1]
            for i in range(1, len(window))
        ]

        amplitude = max(window) - min(window)

        direction_changes = sum(
            differences[i] * differences[i - 1] < 0
            for i in range(1, len(differences))
        )

        if (
            amplitude > value_range * NOISE_FACTOR
            and direction_changes >= 2
        ):

            alerts.append(create_alert(
                "noise",
                "warning",
                f"Excessive oscillations: {amplitude:.2f}."
            ))


    # 6. LEVEL SHIFT
    if len(values) >= LEVEL_SHIFT_WINDOW * 2:

        window = values[-(LEVEL_SHIFT_WINDOW * 2):]

        previous_window = window[:LEVEL_SHIFT_WINDOW]
        current_window = window[LEVEL_SHIFT_WINDOW:]

        shift = abs(
            mean(current_window)
            - mean(previous_window)
        )

        previous_spread = (
            max(previous_window) - min(previous_window)
        )

        current_spread = (
            max(current_window) - min(current_window)
        )

        if (
            shift > value_range * LEVEL_SHIFT_FACTOR
            and previous_spread <= value_range * 0.2
            and current_spread <= value_range * 0.2
        ):

            alerts.append(create_alert(
                "level_shift",
                "warning",
                f"Persistent level change: {shift:.2f}."
            ))

    return alerts


# 7. MISSING DATA
def detect_missing_data(
    last_timestamp: datetime,
    current_timestamp: datetime
) -> dict | None:

    elapsed = (
        current_timestamp - last_timestamp
    ).total_seconds()

    if elapsed > MISSING_DATA_TIMEOUT:

        return create_alert(
            "missing_data",
            "warning",
            f"No sensor readings for {elapsed:.1f} seconds."
        )

    return None