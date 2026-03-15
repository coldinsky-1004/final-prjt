from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RetryConfig:
    max_retries: int = 4
    base_delay_seconds: float = 1.0
    max_delay_seconds: float = 16.0
    jitter_seconds: float = 0.2
    timeout_seconds: float = 10.0


@dataclass(frozen=True)
class PipelineConfig:
    api_url: str
    station_id: str
    poll_interval_seconds: int = 60
    output_json_path: str = "output/weather_records.json"
    output_csv_path: str = "output/weather_records.csv"
    retry: RetryConfig = RetryConfig()


@dataclass(frozen=True)
class Period:
    start: datetime
    end: datetime

    def contains(self, value: datetime) -> bool:
        return self.start <= value <= self.end
