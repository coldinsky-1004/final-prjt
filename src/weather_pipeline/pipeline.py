from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from .api_client import WeatherAPIClient
from .config import Period, PipelineConfig
from .io_utils import write_records_csv, write_records_json, write_summary_json
from .models import ValidationError, WeatherRecord, validate_and_normalize
from .processing import mark_outliers_iqr, summarize_period


@dataclass
class RunStats:
    fetched: int = 0
    valid: int = 0
    invalid: int = 0


class WeatherPipeline:
    def __init__(self, config: PipelineConfig) -> None:
        self.config = config
        self.client = WeatherAPIClient(config.api_url, config.retry)

    def _normalize_response(self, payload: Any) -> list[dict[str, Any]]:
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
        if isinstance(payload, dict):
            if "data" in payload and isinstance(payload["data"], list):
                return [item for item in payload["data"] if isinstance(item, dict)]
            return [payload]
        return []

    def fetch_and_validate(self) -> tuple[list[WeatherRecord], RunStats]:
        raw = self.client.fetch_json()
        rows = self._normalize_response(raw)

        dedupe: set[tuple[str, datetime]] = set()
        records: list[WeatherRecord] = []
        stats = RunStats(fetched=len(rows))

        for item in rows:
            item.setdefault("station_id", self.config.station_id)
            try:
                record = validate_and_normalize(item)
            except ValidationError:
                stats.invalid += 1
                continue

            dedupe_key = (record.station_id, record.timestamp)
            if dedupe_key in dedupe:
                continue
            dedupe.add(dedupe_key)

            stats.valid += 1
            records.append(record)

        return records, stats

    def run_once(self, period_hours: int = 24) -> dict[str, object]:
        records, stats = self.fetch_and_validate()

        if records:
            mark_outliers_iqr(records)

        now = datetime.now(timezone.utc)
        period = Period(start=now - timedelta(hours=period_hours), end=now)
        summary = summarize_period(records, period)
        summary["fetched"] = stats.fetched
        summary["valid"] = stats.valid
        summary["invalid"] = stats.invalid

        write_records_json(self.config.output_json_path, records)
        write_records_csv(self.config.output_csv_path, records)
        summary_path = self.config.output_json_path.replace(".json", ".summary.json")
        write_summary_json(summary_path, summary)

        return summary
