from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from weather_pipeline.config import Period
from weather_pipeline.models import WeatherRecord
from weather_pipeline.processing import mark_outliers_iqr, min_max_temperature, summarize_period


def _record(temp: float, offset_hours: int = 0) -> WeatherRecord:
    return WeatherRecord(
        timestamp=datetime.now(timezone.utc) + timedelta(hours=offset_hours),
        station_id="seoul-001",
        temperature_c=temp,
    )


class ProcessingTest(unittest.TestCase):
    def test_min_max_temperature_single_pass(self) -> None:
        records = [_record(1.0), _record(-3.0), _record(7.5), _record(4.0)]
        self.assertEqual(min_max_temperature(records), (-3.0, 7.5))

    def test_mark_outliers_iqr_sets_flag(self) -> None:
        records = [_record(10), _record(11), _record(12), _record(50)]
        mark_outliers_iqr(records)
        self.assertTrue(records[-1].outlier)

    def test_period_summary(self) -> None:
        now = datetime.now(timezone.utc)
        records = [
            WeatherRecord(timestamp=now - timedelta(hours=1), station_id="s", temperature_c=3.0),
            WeatherRecord(timestamp=now - timedelta(hours=30), station_id="s", temperature_c=-1.0),
        ]
        period = Period(start=now - timedelta(hours=24), end=now)
        summary = summarize_period(records, period)
        self.assertEqual(summary["count"], 1)
        self.assertEqual(summary["min_temperature_c"], 3.0)
        self.assertEqual(summary["max_temperature_c"], 3.0)


if __name__ == "__main__":
    unittest.main()
