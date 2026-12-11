from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.entities import (
    Variant,
    VariantStatus
)

from app.schemas.content import VariantResponse
from app.schemas.review import ReviewResponse

from app.services.review import (
    approve_variant,
    reject_variant
)


router = APIRouter(
    prefix="/api",
    tags=["Human Review"]
)


@router.get(
    "/review/queue",
    response_model=list[VariantResponse]
)
def review_queue(
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(Variant)
        .where(
            Variant.status == VariantStatus.DRAFT
        )
        .order_by(Variant.id)
    ).all()


@router.post(
    "/variants/{variant_id}/approve",
    response_model=ReviewResponse
)
def approve(
    variant_id: int,
    db: Session = Depends(get_db)
):
    variant = approve_variant(
        db,
        variant_id
    )

    return ReviewResponse(
        id=variant.id,
        status=variant.status,
        message="Variant approved successfully."
    )


@router.post(
    "/variants/{variant_id}/reject",
    response_model=ReviewResponse
)
def reject(
    variant_id: int,
    db: Session = Depends(get_db)
):
    variant = reject_variant(
        db,
        variant_id
    )

    return ReviewResponse(
        id=variant.id,
        status=variant.status,
        message="Variant rejected successfully."
    )
