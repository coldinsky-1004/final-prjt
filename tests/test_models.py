from __future__ import annotations

import unittest

from weather_pipeline.models import ValidationError, validate_and_normalize


class ModelsTest(unittest.TestCase):
    def test_validate_and_normalize_success(self) -> None:
        payload = {
            "timestamp": "2026-03-15T10:00:00Z",
            "station_id": "seoul-001",
            "temperature": 12.5,
            "humidity": 45,
        }
        record = validate_and_normalize(payload)
        self.assertEqual(record.temperature_c, 12.5)
        self.assertEqual(record.humidity, 45.0)

    def test_validate_and_normalize_missing_required(self) -> None:
        payload = {
            "timestamp": "2026-03-15T10:00:00Z",
            "temperature": 12.5,
        }
        with self.assertRaises(ValidationError):
            validate_and_normalize(payload)


if __name__ == "__main__":
    unittest.main()
