import hashlib

from datetime import datetime, timezone

from fastapi import HTTPException

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings

from app.models.entities import (
    Platform,
    VariantStatus,
    ScheduledJob,
    JobStatus
)

from app.services.review import get_variant_or_404
from app.services.validation import validate_caption


def generate_idempotency_key(
    variant_id: int,
    scheduled_at: datetime
):
    normalized_time = scheduled_at.astimezone(
        timezone.utc
    )

    raw_key = (
        f"{variant_id}:"
        f"{normalized_time.isoformat()}"
    )

    return hashlib.sha256(
        raw_key.encode("utf-8")
    ).hexdigest()


def resolve_adapter(platform):
    if platform == Platform.MASTODON:
        adapter = settings.PUBLISHER_ADAPTER

        if adapter not in ("mastodon", "mock"):
            raise HTTPException(
                status_code=503,
                detail="Unsupported publisher configuration."
            )

        return adapter

    if platform == Platform.X:
        return "mock_x"

    if platform == Platform.LINKEDIN:
        return "mock_linkedin"

    raise HTTPException(
        status_code=422,
        detail="Unsupported platform."
    )


def create_scheduled_job(
    db: Session,
    variant_id: int,
    scheduled_at: datetime
):
    if scheduled_at.tzinfo is None:
        raise HTTPException(
            status_code=422,
            detail="Timezone information is required."
        )

    scheduled_at = scheduled_at.astimezone(
        timezone.utc
    )

    if scheduled_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=422,
            detail="Scheduled time must be in the future."
        )

    # Serialize SQLite writes during authorization.
    if db.get_bind().dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    variant = get_variant_or_404(
        db,
        variant_id
    )

    if variant.status != VariantStatus.APPROVED:
        raise HTTPException(
            status_code=409,
            detail=(
                "Only approved variants can be scheduled."
            )
        )

    result = validate_caption(
        variant.platform,
        variant.caption
    )

    if not result["valid"]:
        raise HTTPException(
            status_code=422,
            detail=result["errors"]
        )

    idempotency_key = generate_idempotency_key(
        variant.id,
        scheduled_at
    )

    query = select(ScheduledJob).where(
        ScheduledJob.idempotency_key == idempotency_key
    )

    existing = db.scalar(query)

    if existing is not None:
        return existing

    job = ScheduledJob(
        variant_id=variant.id,
        scheduled_at=scheduled_at,
        idempotency_key=idempotency_key,
        adapter_name=resolve_adapter(
            variant.platform
        ),
        caption_snapshot=variant.caption,
        status=JobStatus.PENDING,
        retry_count=0
    )

    db.add(job)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        existing = db.scalar(query)

        if existing is not None:
            return existing

        raise HTTPException(
            status_code=409,
            detail="Scheduling conflict."
        )

    db.refresh(job)

    return job
