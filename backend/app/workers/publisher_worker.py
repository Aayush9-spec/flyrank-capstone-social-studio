import asyncio
import logging
import os

from app.config import settings
from app.database import SessionLocal

from app.adapters.factory import get_publisher

from app.repositories.jobs import (
    claim_next_job
)

from app.services.execution import (
    execute_job
)


logger = logging.getLogger(
    "social_studio.worker"
)


async def process_once(
    session_factory=SessionLocal,
    publisher_factory=get_publisher
):

    claim = claim_next_job(
        session_factory
    )

    if claim is None:
        return False

    logger.info(
        "Claimed job=%s attempt=%s adapter=%s",
        claim.job_id,
        claim.attempt_number,
        claim.adapter_name
    )

    await execute_job(
        claim,
        session_factory,
        publisher_factory
    )

    logger.info(
        "Finished processing job=%s",
        claim.job_id
    )

    return True


async def run_worker(
    session_factory=SessionLocal,
    publisher_factory=get_publisher,
    crash_after_publish=False
):

    if not settings.WORKER_ENABLED:

        raise RuntimeError(
            "Worker is disabled. Set "
            "WORKER_ENABLED=true explicitly."
        )

    if settings.SCHEDULER_INTERVAL_SECONDS <= 0:
        raise RuntimeError(
            "Polling interval must be positive."
        )

    if (
        settings.WORKER_LEASE_SECONDS
        <= settings.PUBLISH_TIMEOUT_SECONDS + 15
    ):
        raise RuntimeError(
            "Worker lease must exceed "
            "the publishing timeout."
        )

    if settings.MAX_PUBLISH_RETRIES < 0:
        raise RuntimeError(
            "Retry count cannot be negative."
        )

    logger.info(
        "Worker started. Polling every %s seconds.",
        settings.SCHEDULER_INTERVAL_SECONDS
    )

    if crash_after_publish:

        original_factory = publisher_factory

        class CrashPublisher:

            def __init__(self, publisher):
                self.publisher = publisher

            async def publish(self, **kwargs):

                result = await self.publisher.publish(
                    **kwargs
                )

                print(
                    "DEMO: External publishing "
                    "succeeded. Simulating crash "
                    "before database commit.",
                    flush=True
                )

                print(
                    "External ID:",
                    result.external_id,
                    flush=True
                )

                print(
                    "Live URL:",
                    result.live_url,
                    flush=True
                )

                os._exit(91)

        def crash_factory(*args, **kwargs):

            return CrashPublisher(
                original_factory(
                    *args,
                    **kwargs
                )
            )

        publisher_factory = crash_factory

    while True:

        try:

            processed = await process_once(
                session_factory,
                publisher_factory
            )

            if not processed:

                await asyncio.sleep(
                    settings.SCHEDULER_INTERVAL_SECONDS
                )

        except asyncio.CancelledError:
            raise

        except Exception as exc:

            logger.error(
                "Worker iteration failed: %s",
                type(exc).__name__
            )

            await asyncio.sleep(
                settings.SCHEDULER_INTERVAL_SECONDS
            )
