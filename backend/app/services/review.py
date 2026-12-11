from fastapi import HTTPException

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models.entities import (
    Variant,
    VariantStatus,
    ScheduledJob,
    JobStatus
)

from app.services.validation import validate_caption


ACTIVE_JOB_STATUSES = (
    JobStatus.PENDING,
    JobStatus.PROCESSING,
    JobStatus.RETRYING,
    JobStatus.UNCERTAIN
)


def get_variant_or_404(
    db: Session,
    variant_id: int
):
    variant = db.get(Variant, variant_id)

    if variant is None:
        raise HTTPException(
            status_code=404,
            detail="Variant not found."
        )

    return variant


def ensure_no_active_jobs(
    db: Session,
    variant_id: int
):
    job = db.scalar(
        select(ScheduledJob)
        .where(
            ScheduledJob.variant_id == variant_id,
            ScheduledJob.status.in_(
                ACTIVE_JOB_STATUSES
            )
        )
        .limit(1)
    )

    if job is not None:
        raise HTTPException(
            status_code=409,
            detail=(
                "Variant has an active publishing job. "
                "It cannot be edited or rejected."
            )
        )


def approve_variant(
    db: Session,
    variant_id: int
):
    if db.get_bind().dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    variant = get_variant_or_404(
        db,
        variant_id
    )

    if variant.status == VariantStatus.PUBLISHED:
        raise HTTPException(
            status_code=409,
            detail="Published variants cannot be approved."
        )

    if variant.status == VariantStatus.REJECTED:
        raise HTTPException(
            status_code=409,
            detail=(
                "Rejected variants must be edited "
                "before approval."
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

    if variant.status == VariantStatus.APPROVED:
        return variant

    variant.status = VariantStatus.APPROVED

    db.commit()
    db.refresh(variant)

    return variant


def reject_variant(
    db: Session,
    variant_id: int
):
    if db.get_bind().dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    variant = get_variant_or_404(
        db,
        variant_id
    )

    if variant.status == VariantStatus.PUBLISHED:
        raise HTTPException(
            status_code=409,
            detail="Published variants cannot be rejected."
        )

    ensure_no_active_jobs(
        db,
        variant.id
    )

    if variant.status == VariantStatus.REJECTED:
        return variant

    variant.status = VariantStatus.REJECTED

    db.commit()
    db.refresh(variant)

    return variant
