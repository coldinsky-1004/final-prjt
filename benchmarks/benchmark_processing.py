from __future__ import annotations

import random
import time
from datetime import datetime, timedelta, timezone

from weather_pipeline.config import Period
from weather_pipeline.models import WeatherRecord
from weather_pipeline.processing import mark_outliers_iqr, summarize_period


def generate_records(n: int) -> list[WeatherRecord]:
    now = datetime.now(timezone.utc)
    records: list[WeatherRecord] = []
    for i in range(n):
        records.append(
            WeatherRecord(
                timestamp=now - timedelta(minutes=i),
                station_id=f"station-{i % 20}",
                temperature_c=random.uniform(-10.0, 35.0),
            )
        )
    return records


def run_benchmark(size: int) -> None:
    records = generate_records(size)
    start = time.perf_counter()
    mark_outliers_iqr(records)
    period = Period(
        start=datetime.now(timezone.utc) - timedelta(hours=24),
        end=datetime.now(timezone.utc),
    )
    summary = summarize_period(records, period)
    elapsed = time.perf_counter() - start
    print(f"size={size} elapsed={elapsed:.4f}s count={summary['count']} outliers={summary['outlier_count']}")


if __name__ == "__main__":
    for n in (1000, 5000, 10000):
        run_benchmark(n)
