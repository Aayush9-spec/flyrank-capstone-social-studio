from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, text, func

from app.config import settings

from app.models.entities import (
    ScheduledJob,
    PublishAttempt,
    Variant,
    VariantStatus,
    JobStatus
)


def utc_now():
    return datetime.now(timezone.utc)


def as_utc(value):

    if value.tzinfo is None:
        return value.replace(
            tzinfo=timezone.utc
        )

    return value.astimezone(timezone.utc)


def begin_write(db):

    if db.get_bind().dialect.name != "sqlite":
        raise RuntimeError(
            "This worker requires SQLite."
        )

    db.execute(text("BEGIN IMMEDIATE"))


@dataclass(frozen=True)
class ClaimedJob:

    job_id: int
    variant_id: int
    platform: str
    adapter_name: str
    caption: str
    idempotency_key: str
    attempt_number: int
    retry_count: int


def get_latest_attempt(db, job_id):

    return db.scalar(
        select(PublishAttempt)
        .where(
            PublishAttempt.job_id == job_id
        )
        .order_by(
            PublishAttempt.attempt_number.desc()
        )
        .limit(1)
    )


def get_first_attempt(db, job_id):

    return db.scalar(
        select(PublishAttempt)
        .where(
            PublishAttempt.job_id == job_id
        )
        .order_by(
            PublishAttempt.attempt_number
        )
        .limit(1)
    )


def has_uncertain_history(db, job_id):

    return db.scalar(
        select(PublishAttempt.id)
        .where(
            PublishAttempt.job_id == job_id,
            PublishAttempt.result.in_(
                ["uncertain", "interrupted"]
            )
        )
        .limit(1)
    ) is not None


def within_recovery_window(
    db,
    job,
    now
):

    if job.adapter_name != "mastodon":
        return True

    first = get_first_attempt(
        db,
        job.id
    )

    if first is None:
        return False

    age = (
        as_utc(now)
        - as_utc(first.created_at)
    ).total_seconds()

    return (
        0 <= age
        < settings.REAL_RECOVERY_WINDOW_SECONDS
    )


def recover_expired_jobs(
    db,
    now
):

    jobs = db.scalars(
        select(ScheduledJob)
        .where(
            ScheduledJob.status
            == JobStatus.PROCESSING,
            ScheduledJob.lease_expires_at <= now
        )
    ).all()

    for job in jobs:

        attempt = get_latest_attempt(
            db,
            job.id
        )

        if attempt is not None:
            if attempt.result == "started":
                attempt.result = "interrupted"
                attempt.error = (
                    "Worker lease expired."
                )

        job.retry_count += 1
        job.lease_expires_at = None

        safe = within_recovery_window(
            db,
            job,
            now
        )

        if (
            not safe
            or job.retry_count
            > settings.MAX_PUBLISH_RETRIES
        ):
            job.status = JobStatus.UNCERTAIN
            job.next_attempt_at = None

        else:
            job.status = JobStatus.RETRYING
            job.next_attempt_at = now


def claim_next_job(
    session_factory,
    now=None
):

    now = now or utc_now()

    with session_factory() as db:

        begin_write(db)

        recover_expired_jobs(
            db,
            now
        )

        db.flush()

        while True:

            job = db.scalar(
                select(ScheduledJob)
                .where(
                    (
                        (
                            ScheduledJob.status
                            == JobStatus.PENDING
                        )
                        & (
                            ScheduledJob.scheduled_at
                            <= now
                        )
                    )
                    |
                    (
                        (
                            ScheduledJob.status
                            == JobStatus.RETRYING
                        )
                        & (
                            ScheduledJob.next_attempt_at
                            <= now
                        )
                    )
                )
                .order_by(
                    ScheduledJob.scheduled_at,
                    ScheduledJob.id
                )
                .limit(1)
            )

            if job is None:
                db.commit()
                return None

            if (
                has_uncertain_history(db, job.id)
                and not within_recovery_window(
                    db,
                    job,
                    now
                )
            ):
                job.status = JobStatus.UNCERTAIN
                job.next_attempt_at = None

                db.flush()
                continue

            variant = db.get(
                Variant,
                job.variant_id
            )

            if (
                variant is None
                or variant.status not in (
                    VariantStatus.APPROVED,
                    VariantStatus.PUBLISHED
                )
                or variant.caption
                != job.caption_snapshot
            ):
                job.status = JobStatus.FAILED
                job.next_attempt_at = None

                number = db.scalar(
                    select(
                        func.max(
                            PublishAttempt.attempt_number
                        )
                    )
                    .where(
                        PublishAttempt.job_id
                        == job.id
                    )
                ) or 0

                db.add(
                    PublishAttempt(
                        job_id=job.id,
                        attempt_number=number + 1,
                        result="failed",
                        error=(
                            "Approval or caption "
                            "snapshot is invalid."
                        ),
                        created_at=now
                    )
                )

                db.flush()
                continue

            latest = db.scalar(
                select(
                    func.max(
                        PublishAttempt.attempt_number
                    )
                )
                .where(
                    PublishAttempt.job_id == job.id
                )
            ) or 0

            attempt_number = latest + 1

            job.status = JobStatus.PROCESSING

            job.lease_expires_at = (
                now
                + timedelta(
                    seconds=settings.WORKER_LEASE_SECONDS
                )
            )

            job.next_attempt_at = None

            db.add(
                PublishAttempt(
                    job_id=job.id,
                    attempt_number=attempt_number,
                    result="started",
                    created_at=now
                )
            )

            claimed = ClaimedJob(
                job_id=job.id,
                variant_id=variant.id,
                platform=variant.platform.value,
                adapter_name=job.adapter_name,
                caption=job.caption_snapshot,
                idempotency_key=job.idempotency_key,
                attempt_number=attempt_number,
                retry_count=job.retry_count
            )

            db.commit()

            return claimed


def finish_attempt(
    session_factory,
    claim,
    *,
    result,
    status,
    error=None,
    external_id=None,
    live_url=None,
    retry_delay=None,
    now=None
):

    now = now or utc_now()

    with session_factory() as db:

        begin_write(db)

        job = db.get(
            ScheduledJob,
            claim.job_id
        )

        if (
            job is None
            or job.status != JobStatus.PROCESSING
        ):
            return False

        attempt = get_latest_attempt(
            db,
            job.id
        )

        if (
            attempt is None
            or attempt.attempt_number
            != claim.attempt_number
            or attempt.result != "started"
        ):
            return False

        attempt.result = result
        attempt.error = error

        db.flush()

        if status == JobStatus.RETRYING:

            job.retry_count += 1

            next_time = (
                now
                + timedelta(
                    seconds=retry_delay or 1
                )
            )

            uncertain = has_uncertain_history(
                db,
                job.id
            )

            if (
                job.retry_count
                > settings.MAX_PUBLISH_RETRIES
            ):
                status = (
                    JobStatus.UNCERTAIN
                    if uncertain
                    else JobStatus.FAILED
                )

            elif (
                uncertain
                and not within_recovery_window(
                    db,
                    job,
                    next_time
                )
            ):
                status = JobStatus.UNCERTAIN

            else:
                job.next_attempt_at = next_time

        if status == JobStatus.FAILED:

            if has_uncertain_history(
                db,
                job.id
            ):
                status = JobStatus.UNCERTAIN

        job.status = status
        job.lease_expires_at = None

        if status != JobStatus.RETRYING:
            job.next_attempt_at = None

        if status == JobStatus.PUBLISHED:

            job.external_id = external_id
            job.live_url = live_url

            variant = db.get(
                Variant,
                job.variant_id
            )

            if variant is not None:
                variant.status = (
                    VariantStatus.PUBLISHED
                )

        db.commit()

        return True
