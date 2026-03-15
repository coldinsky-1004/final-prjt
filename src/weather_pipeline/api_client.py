from __future__ import annotations

import json
import random
import time
import uuid
from typing import Any
from urllib import error, request

from .config import RetryConfig


class APIClientError(Exception):
    pass


class WeatherAPIClient:
    def __init__(self, api_url: str, retry_config: RetryConfig) -> None:
        self.api_url = api_url
        self.retry = retry_config

    def _is_retryable_status(self, status_code: int) -> bool:
        return status_code == 429 or 500 <= status_code <= 599

    def fetch_json(self) -> dict[str, Any]:
        request_id = str(uuid.uuid4())
        last_error: Exception | None = None

        for attempt in range(self.retry.max_retries + 1):
            req = request.Request(
                self.api_url,
                headers={
                    "Accept": "application/json",
                    "X-Request-Id": request_id,
                },
                method="GET",
            )

            try:
                with request.urlopen(req, timeout=self.retry.timeout_seconds) as resp:
                    status = getattr(resp, "status", 200)
                    body = resp.read().decode("utf-8")
                    if status >= 400:
                        if self._is_retryable_status(status):
                            raise APIClientError(f"retryable status: {status}")
                        raise APIClientError(f"non-retryable status: {status}")
                    return json.loads(body)

            except error.HTTPError as exc:
                last_error = exc
                if not self._is_retryable_status(exc.code):
                    raise APIClientError(f"http error {exc.code} (non-retryable)") from exc
            except (error.URLError, TimeoutError, json.JSONDecodeError, APIClientError) as exc:
                last_error = exc

            if attempt >= self.retry.max_retries:
                break

            delay = min(self.retry.base_delay_seconds * (2 ** attempt), self.retry.max_delay_seconds)
            jitter = random.uniform(0.0, self.retry.jitter_seconds)
            time.sleep(delay + jitter)

        raise APIClientError(f"failed after retries, request_id={request_id}") from last_error
