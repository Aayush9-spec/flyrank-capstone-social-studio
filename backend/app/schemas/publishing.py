from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MockPostResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    platform: str
    caption: str
    idempotency_key: str
    created_at: datetime


class PublisherInfoResponse(BaseModel):
    platform: str
    adapter: str
    mode: str
    configured: bool
