import math

from app.config import settings


def calculate_retry_delay(
    retry_count: int,
    retry_after: float | None = None
) -> float:

    exponent = min(
        max(retry_count - 1, 0),
        20
    )

    exponential_delay = (
        settings.RETRY_BASE_SECONDS
        * (2 ** exponent)
    )

    delay = min(
        exponential_delay,
        settings.RETRY_MAX_SECONDS
    )

    if retry_after is not None:
        if math.isfinite(retry_after):
            delay = max(
                delay,
                retry_after
            )

    return max(1.0, float(delay))


def retries_exhausted(
    retry_count: int
) -> bool:

    return (
        retry_count
        > settings.MAX_PUBLISH_RETRIES
    )
