from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.entities import (
    Post,
    Campaign,
    Variant,
    VariantStatus
)

from app.schemas.content import (
    PostCreate,
    PostResponse,
    CampaignCreate,
    CampaignResponse,
    VariantResponse,
    VariantEdit,
    ValidationRequest,
    ValidationResponse
)

from app.services.ingestion import (
    ingest_post,
    IngestionError
)

from app.services.generation import (
    generate_all_variants,
    GenerationError
)

from app.services.validation import (
    validate_caption,
    PROFILES
)


from sqlalchemy import text
from app.services.review import ensure_no_active_jobs


router = APIRouter(prefix="/api")


# Create a blog post
@router.post(
    "/posts",
    response_model=PostResponse,
    status_code=201,
    tags=["Posts"]
)
async def create_post(
    data: PostCreate,
    db: Session = Depends(get_db)
):
    try:
        post = await ingest_post(data)
    except IngestionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    db.add(post)
    db.commit()
    db.refresh(post)

    return post


# List all blog posts
@router.get(
    "/posts",
    response_model=list[PostResponse],
    tags=["Posts"]
)
def list_posts(
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(Post).order_by(Post.id.desc())
    ).all()


# Retrieve a specific blog post
@router.get(
    "/posts/{post_id}",
    response_model=PostResponse,
    tags=["Posts"]
)
def get_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found."
        )

    return post


# Create a campaign
@router.post(
    "/campaigns",
    response_model=CampaignResponse,
    status_code=201,
    tags=["Campaigns"]
)
def create_campaign(
    data: CampaignCreate,
    db: Session = Depends(get_db)
):
    if db.get(Post, data.post_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Source post not found."
        )

    campaign = Campaign(
        post_id=data.post_id
    )

    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    return campaign


# List all campaigns
@router.get(
    "/campaigns",
    response_model=list[CampaignResponse],
    tags=["Campaigns"]
)
def list_campaigns(
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(Campaign).order_by(
            Campaign.id.desc()
        )
    ).all()


# Generate platform-specific variants
@router.post(
    "/campaigns/{campaign_id}/generate",
    response_model=list[VariantResponse],
    tags=["Campaigns"]
)
def generate_variants(
    campaign_id: int,
    db: Session = Depends(get_db)
):
    campaign = db.get(
        Campaign,
        campaign_id
    )

    if campaign is None:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found."
        )

    query = (
        select(Variant)
        .where(
            Variant.campaign_id == campaign_id
        )
        .order_by(Variant.id)
    )

    existing = db.scalars(query).all()

    if existing:
        return existing

    post = db.get(
        Post,
        campaign.post_id
    )

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Source post not found."
        )

    try:
        generated = generate_all_variants(post)
    except GenerationError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    for item in generated:
        variant = Variant(
            campaign_id=campaign.id,
            platform=item["platform"],
            caption=item["caption"],
            status=VariantStatus.DRAFT
        )

        db.add(variant)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        existing = db.scalars(query).all()

        if existing:
            return existing

        raise HTTPException(
            status_code=409,
            detail="Variant generation conflict."
        )

    return db.scalars(query).all()


# List campaign variants
@router.get(
    "/campaigns/{campaign_id}/variants",
    response_model=list[VariantResponse],
    tags=["Variants"]
)
def list_variants(
    campaign_id: int,
    db: Session = Depends(get_db)
):
    if db.get(Campaign, campaign_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found."
        )

    return db.scalars(
        select(Variant)
        .where(
            Variant.campaign_id == campaign_id
        )
        .order_by(Variant.id)
    ).all()


# Retrieve a specific variant
@router.get(
    "/variants/{variant_id}",
    response_model=VariantResponse,
    tags=["Variants"]
)
def get_variant(
    variant_id: int,
    db: Session = Depends(get_db)
):
    variant = db.get(
        Variant,
        variant_id
    )

    if variant is None:
        raise HTTPException(
            status_code=404,
            detail="Variant not found."
        )

    return variant


# Edit and validate a variant
@router.patch(
    "/variants/{variant_id}",
    response_model=VariantResponse,
    tags=["Variants"]
)
def edit_variant(
    variant_id: int,
    data: VariantEdit,
    db: Session = Depends(get_db)
):
    if db.get_bind().dialect.name == "sqlite":
        db.execute(text("BEGIN IMMEDIATE"))

    variant = db.get(
        Variant,
        variant_id
    )

    if variant is None:
        raise HTTPException(
            status_code=404,
            detail="Variant not found."
        )

    if variant.status == VariantStatus.PUBLISHED:
        raise HTTPException(
            status_code=409,
            detail="Published variants cannot be edited."
        )

    ensure_no_active_jobs(db, variant.id)

    result = validate_caption(
        variant.platform,
        data.caption
    )

    if not result["valid"]:
        raise HTTPException(
            status_code=422,
            detail=result["errors"]
        )

    variant.caption = data.caption
    variant.status = VariantStatus.DRAFT

    db.commit()
    db.refresh(variant)

    return variant


# Validate a caption
@router.post(
    "/validate",
    response_model=ValidationResponse,
    tags=["Validation"]
)
def validate_variant(
    data: ValidationRequest
):
    return validate_caption(
        data.platform,
        data.caption
    )


# List platform constraint profiles
@router.get(
    "/platforms",
    tags=["Validation"]
)
def list_platforms():
    return [
        {
            "platform": platform.value,
            "max_length": profile.max_length,
            "max_hashtags": profile.max_hashtags,
            "tone": profile.tone
        }
        for platform, profile in PROFILES.items()
    ]