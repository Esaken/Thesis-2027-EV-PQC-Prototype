"""Logging configuration for the prototype."""

from __future__ import annotations

import logging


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

