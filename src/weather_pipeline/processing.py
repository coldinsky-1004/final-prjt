from __future__ import annotations

from datetime import datetime
from typing import Iterable

from .config import Period
from .models import WeatherRecord


def filter_by_period(records: Iterable[WeatherRecord], period: Period) -> list[WeatherRecord]:
    return [record for record in records if period.contains(record.timestamp)]


def min_max_temperature(records: Iterable[WeatherRecord]) -> tuple[float, float] | None:
    iterator = iter(records)
    first = next(iterator, None)
    if first is None:
        return None

    min_temp = first.temperature_c
    max_temp = first.temperature_c

    for record in iterator:
        t = record.temperature_c
        if t < min_temp:
            min_temp = t
        if t > max_temp:
            max_temp = t

    return min_temp, max_temp


def _percentile(sorted_values: list[float], p: float) -> float:
    if not sorted_values:
        raise ValueError("empty values")

    if len(sorted_values) == 1:
        return sorted_values[0]

    pos = (len(sorted_values) - 1) * p
    low = int(pos)
    high = min(low + 1, len(sorted_values) - 1)
    frac = pos - low
    return sorted_values[low] * (1 - frac) + sorted_values[high] * frac


def mark_outliers_iqr(records: list[WeatherRecord], factor: float = 1.5) -> tuple[float, float] | None:
    if len(records) < 4:
        for record in records:
            record.outlier = False
        return None

    temperatures = sorted(record.temperature_c for record in records)
    q1 = _percentile(temperatures, 0.25)
    q3 = _percentile(temperatures, 0.75)
    iqr = q3 - q1
    lower = q1 - factor * iqr
    upper = q3 + factor * iqr

    for record in records:
        record.outlier = record.temperature_c < lower or record.temperature_c > upper

    return lower, upper


def summarize_period(records: list[WeatherRecord], period: Period) -> dict[str, object]:
    selected = filter_by_period(records, period)
    bounds = min_max_temperature(selected)

    return {
        "start": period.start.isoformat(),
        "end": period.end.isoformat(),
        "count": len(selected),
        "min_temperature_c": None if bounds is None else bounds[0],
        "max_temperature_c": None if bounds is None else bounds[1],
        "outlier_count": sum(1 for r in selected if r.outlier),
    }
