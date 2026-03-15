from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI

app = FastAPI(
    title="Weather Pipeline API",
    description="Swagger UI for weather pipeline service",
    version="1.0.0",
)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {
        "message": "Weather Pipeline API is running",
        "docs": "/docs",
    }
