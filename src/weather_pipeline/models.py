from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any


class ValidationError(Exception):
    pass


@dataclass
class WeatherRecord:
    timestamp: datetime
    station_id: str
    temperature_c: float
    humidity: float | None = None
    pressure_hpa: float | None = None
    wind_speed_ms: float | None = None
    conditions: str | None = None
    outlier: bool = False

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["timestamp"] = self.timestamp.isoformat()
        return payload


REQUIRED_FIELDS = ("timestamp", "station_id", "temperature")


def _parse_timestamp(raw_value: Any) -> datetime:
    if not isinstance(raw_value, str):
        raise ValidationError("timestamp must be a string in ISO format")
    try:
        dt = datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValidationError("timestamp is not valid ISO format") from exc

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _validate_float(raw_value: Any, field: str, low: float, high: float, required: bool = False) -> float | None:
    if raw_value is None:
        if required:
            raise ValidationError(f"{field} is required")
        return None
    try:
        value = float(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field} must be numeric") from exc
    if not (low <= value <= high):
        raise ValidationError(f"{field} out of range [{low}, {high}]")
    return value


def validate_and_normalize(payload: dict[str, Any]) -> WeatherRecord:
    for field in REQUIRED_FIELDS:
        if field not in payload:
            raise ValidationError(f"missing required field: {field}")

    timestamp = _parse_timestamp(payload["timestamp"])
    station_id = str(payload["station_id"]).strip()
    if not station_id:
        raise ValidationError("station_id cannot be empty")

    temperature_c = _validate_float(payload.get("temperature"), "temperature", -80.0, 70.0, required=True)
    humidity = _validate_float(payload.get("humidity"), "humidity", 0.0, 100.0)
    pressure_hpa = _validate_float(payload.get("pressure"), "pressure", 850.0, 1100.0)
    wind_speed_ms = _validate_float(payload.get("wind_speed"), "wind_speed", 0.0, 100.0)

    conditions_raw = payload.get("conditions")
    conditions = str(conditions_raw).strip() if conditions_raw is not None else None
    if conditions == "":
        conditions = None

    return WeatherRecord(
        timestamp=timestamp,
        station_id=station_id,
        temperature_c=float(temperature_c),
        humidity=humidity,
        pressure_hpa=pressure_hpa,
        wind_speed_ms=wind_speed_ms,
        conditions=conditions,
    )
