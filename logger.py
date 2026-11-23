"""Logging configuration and experiment records for the prototype."""

from __future__ import annotations

import csv
import logging
from datetime import datetime
from pathlib import Path


RESULT_FIELDS = [
    "timestamp",
    "evse_id",
    "ev_id",
    "status",
    "response_time_ms",
    "message",
]


def get_logger(name: str) -> logging.Logger:
    """Get a named logger with a consistent console format."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s [%(name)s] %(levelname)s: %(message)s")
        )
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def record_authentication_result(
    evse_id: str,
    ev_id: str,
    status: str,
    response_time_ms: float,
    message: str,
) -> Path:
    """Append one EV authorization outcome to the project's CSV results file."""
    results_path = Path(__file__).resolve().parent / "results" / "authentication_log.csv"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not results_path.exists() or results_path.stat().st_size == 0

    row = {
        "timestamp": datetime.now().astimezone().isoformat(timespec="milliseconds"),
        "evse_id": evse_id,
        "ev_id": ev_id,
        "status": status,
        "response_time_ms": round(response_time_ms, 3),
        "message": message,
    }
    with results_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=RESULT_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)
    return results_path
