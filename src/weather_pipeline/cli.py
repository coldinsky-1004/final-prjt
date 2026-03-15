from __future__ import annotations

import argparse
import json
import time

from .config import PipelineConfig, RetryConfig
from .pipeline import WeatherPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Weather pipeline runner")
    parser.add_argument("--api-url", required=True, help="weather API endpoint")
    parser.add_argument("--station-id", required=True, help="default station id")
    parser.add_argument("--poll-seconds", type=int, default=60, help="poll interval")
    parser.add_argument("--period-hours", type=int, default=24, help="analysis period")
    parser.add_argument("--max-cycles", type=int, default=1, help="0 means infinite")
    parser.add_argument("--output-json", default="output/weather_records.json")
    parser.add_argument("--output-csv", default="output/weather_records.csv")
    parser.add_argument("--max-retries", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=10.0)
    return parser


def main() -> None:
    args = build_parser().parse_args()

    retry_cfg = RetryConfig(
        max_retries=args.max_retries,
        timeout_seconds=args.timeout,
    )
    config = PipelineConfig(
        api_url=args.api_url,
        station_id=args.station_id,
        poll_interval_seconds=args.poll_seconds,
        output_json_path=args.output_json,
        output_csv_path=args.output_csv,
        retry=retry_cfg,
    )

    pipeline = WeatherPipeline(config)

    cycle = 0
    while True:
        cycle += 1
        summary = pipeline.run_once(period_hours=args.period_hours)
        print(json.dumps({"cycle": cycle, "summary": summary}, ensure_ascii=False))

        if args.max_cycles > 0 and cycle >= args.max_cycles:
            break
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    main()
