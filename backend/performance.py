import logging
import time
from contextlib import contextmanager


LOGGER = logging.getLogger("datavision_ai.performance")

if not LOGGER.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s [PERF] %(message)s")
    )
    LOGGER.addHandler(handler)
    LOGGER.propagate = False

LOGGER.setLevel(logging.INFO)


def log_timing(operation, duration_seconds, **details):
    detail_text = " ".join(
        f"{key}={value}"
        for key, value in details.items()
    )
    suffix = f" {detail_text}" if detail_text else ""

    LOGGER.info(
        "operation=%s duration_ms=%.2f%s",
        operation,
        duration_seconds * 1000,
        suffix,
    )


@contextmanager
def timed_operation(operation, **details):
    started_at = time.perf_counter()

    try:
        yield
    finally:
        log_timing(
            operation,
            time.perf_counter() - started_at,
            **details,
        )
