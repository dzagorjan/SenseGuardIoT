import unittest
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

# Dodavanje backend direktorija u Python putanju
sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "backend")
)

from app.anomaly_rules import get_sensor_limits
from app.anomaly_detector import (
    detect_anomalies,
    detect_missing_data
)


class TestAnomalyRules(unittest.TestCase):

    # Provjera granicnih vrijednosti elektromotora
    def test_temperature_limits(self):
        limits = get_sensor_limits(
            "electric_motor", "temperature"
        )
        self.assertEqual(limits, (55, 75))

    # Provjera nepoznatog uredaja
    def test_unknown_device(self):
        self.assertIsNone(
            get_sensor_limits("unknown", "temperature")
        )

    # Provjera nepoznatog senzora
    def test_unknown_sensor(self):
        self.assertIsNone(
            get_sensor_limits("electric_motor", "unknown")
        )


class TestAnomalyDetection(unittest.TestCase):

    # Pomocna metoda za testiranje temperature elektromotora
    def detect(self, value, history):
        anomalies = detect_anomalies(
            "electric_motor",
            "temperature",
            value,
            history
        )
        return [a["anomaly_type"] for a in anomalies]

    # Normalno ponasanje senzora
    def test_normal_value(self):
        result = self.detect(65, [63, 64, 65, 64])
        self.assertEqual(result, [])

    # Prekoracenje granicne vrijednosti
    def test_threshold(self):
        result = self.detect(90, [])
        self.assertIn("threshold", result)

    # Nagli skok vrijednosti
    def test_spike(self):
        result = self.detect(90, [64, 65, 66, 65])
        self.assertIn("spike", result)

    # Postupni rast vrijednosti
    def test_drift(self):
        result = self.detect(70, [58, 61, 64, 67])
        self.assertIn("drift", result)

    # Ponavljanje iste vrijednosti
    def test_flatline(self):
        result = self.detect(65, [65, 65, 65, 65])
        self.assertIn("flatline", result)

    # Velike oscilacije vrijednosti
    def test_noise(self):
        result = self.detect(74, [56, 74, 56, 74, 56])
        self.assertIn("noise", result)

    # Nagla i trajna promjena razine
    def test_level_shift(self):
        result = self.detect(72, [58, 59, 58, 71, 72])
        self.assertIn("level_shift", result)

    # Nedostajuci senzorski podaci
    def test_missing_data(self):
        now = datetime.now(timezone.utc)
        last_reading = now - timedelta(seconds=20)

        result = detect_missing_data(last_reading, now)

        self.assertIsNotNone(result)
        self.assertEqual(
            result["anomaly_type"], "missing_data"
        )

    # Pravovremeno primljeni senzorski podaci
    def test_recent_data(self):
        now = datetime.now(timezone.utc)
        last_reading = now - timedelta(seconds=5)

        result = detect_missing_data(last_reading, now)

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)