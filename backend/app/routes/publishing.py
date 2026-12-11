from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db

from app.models.entities import MockPost

from app.schemas.publishing import (
    MockPostResponse,
    PublisherInfoResponse
)

from app.adapters.factory import get_publisher

from app.adapters.errors import (
    PublisherConfigurationError
)


router = APIRouter(
    prefix="/api",
    tags=["Publishing"]
)


@router.get(
    "/publishers",
    response_model=list[PublisherInfoResponse]
)
def list_publishers():

    mastodon_adapter = settings.PUBLISHER_ADAPTER

    try:
        if mastodon_adapter not in ("mastodon", "mock"):
            raise PublisherConfigurationError(
                "Invalid Mastodon configuration."
            )

        get_publisher(mastodon_adapter)

        mastodon_configured = True

    except PublisherConfigurationError:
        mastodon_configured = False

    return [
        PublisherInfoResponse(
            platform="mastodon",
            adapter=mastodon_adapter,
            mode=(
                "real"
                if mastodon_adapter == "mastodon"
                else "mock"
            ),
            configured=mastodon_configured
        ),
        PublisherInfoResponse(
            platform="mock_x",
            adapter="mock_x",
            mode="mock",
            configured=True
        ),
        PublisherInfoResponse(
            platform="mock_linkedin",
            adapter="mock_linkedin",
            mode="mock",
            configured=True
        )
    ]


@router.get(
    "/mock-posts",
    response_model=list[MockPostResponse]
)
def list_mock_posts(
    db: Session = Depends(get_db)
):
    query = select(MockPost).order_by(
        MockPost.id.desc()
    )

    return list(db.scalars(query).all())


@router.get(
    "/mock-posts/{post_id}",
    response_model=MockPostResponse
)
def get_mock_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    post = db.get(MockPost, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Mock post not found."
        )

    return post
