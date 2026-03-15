from __future__ import annotations

import csv
import json
import os
from typing import Iterable

from .models import WeatherRecord


CSV_HEADERS = [
    "timestamp",
    "station_id",
    "temperature_c",
    "humidity",
    "pressure_hpa",
    "wind_speed_ms",
    "conditions",
    "outlier",
]


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def write_records_json(path: str, records: Iterable[WeatherRecord]) -> None:
    _ensure_parent_dir(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in records], f, ensure_ascii=False, indent=2)


def write_records_csv(path: str, records: Iterable[WeatherRecord]) -> None:
    _ensure_parent_dir(path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for r in records:
            writer.writerow(
                {
                    "timestamp": r.timestamp.isoformat(),
                    "station_id": r.station_id,
                    "temperature_c": r.temperature_c,
                    "humidity": r.humidity,
                    "pressure_hpa": r.pressure_hpa,
                    "wind_speed_ms": r.wind_speed_ms,
                    "conditions": r.conditions,
                    "outlier": r.outlier,
                }
            )


def write_summary_json(path: str, summary: dict[str, object]) -> None:
    _ensure_parent_dir(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
