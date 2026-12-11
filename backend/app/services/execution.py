import asyncio

from app.config import settings

from app.adapters.factory import get_publisher

from app.adapters.errors import (
    PermanentPublishError,
    RetryablePublishError,
    RateLimitError,
    UncertainPublishError
)

from app.models.entities import JobStatus

from app.repositories.jobs import (
    finish_attempt
)

from app.services.retry import (
    calculate_retry_delay
)

from app.services.validation import (
    validate_caption
)

from app.models.entities import Platform


async def execute_job(
    claim,
    session_factory,
    publisher_factory=get_publisher
):

    def finish(**kwargs):

        return finish_attempt(
            session_factory,
            claim,
            **kwargs
        )

    validation = validate_caption(
        Platform(claim.platform),
        claim.caption
    )

    if not validation["valid"]:

        return finish(
            result="failed",
            status=JobStatus.FAILED,
            error="; ".join(
                validation["errors"]
            )
        )

    try:

        publisher = publisher_factory(
            claim.adapter_name,
            session_factory=session_factory
        )

        async with asyncio.timeout(
            settings.PUBLISH_TIMEOUT_SECONDS + 5
        ):

            result = await publisher.publish(
                text=claim.caption,
                target=claim.platform,
                idempotency_key=(
                    claim.idempotency_key
                )
            )

    except RateLimitError as exc:

        delay = calculate_retry_delay(
            claim.retry_count + 1,
            exc.retry_after
        )

        return finish(
            result="rate_limited",
            status=JobStatus.RETRYING,
            error=str(exc),
            retry_delay=delay
        )

    except RetryablePublishError as exc:

        delay = calculate_retry_delay(
            claim.retry_count + 1,
            exc.retry_after
        )

        return finish(
            result="retryable",
            status=JobStatus.RETRYING,
            error=str(exc),
            retry_delay=delay
        )

    except PermanentPublishError as exc:

        return finish(
            result="failed",
            status=JobStatus.FAILED,
            error=str(exc)
        )

    except (
        UncertainPublishError,
        TimeoutError
    ):

        delay = calculate_retry_delay(
            claim.retry_count + 1
        )

        return finish(
            result="uncertain",
            status=JobStatus.RETRYING,
            error=(
                "Publishing outcome is unknown."
            ),
            retry_delay=delay
        )

    except Exception as exc:

        return finish(
            result="uncertain",
            status=JobStatus.RETRYING,
            error=(
                "Unexpected publisher error: "
                + type(exc).__name__
            ),
            retry_delay=calculate_retry_delay(
                claim.retry_count + 1
            )
        )

    return finish(
        result="success",
        status=JobStatus.PUBLISHED,
        external_id=result.external_id,
        live_url=result.live_url
    )
