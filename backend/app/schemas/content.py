
from datetime import datetime

from pydantic import (
    BaseModel,
    Field,
    HttpUrl,
    ConfigDict,
    model_validator
)

from app.models.entities import (
    Platform,
    VariantStatus
)


class PostCreate(BaseModel):
    title: str | None = Field(
        default=None,
        max_length=300
    )

    content: str | None = Field(
        default=None,
        min_length=20,
        max_length=100000
    )

    url: HttpUrl | None = None

    @model_validator(mode="after")
    def validate_source(self):
        if bool(self.content) == bool(self.url):
            raise ValueError(
                "Provide either content or URL, not both."
            )

        if self.content and len(self.content.strip()) < 20:
            raise ValueError(
                "Content must contain at least 20 characters."
            )

        return self


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    source_url: str | None
    created_at: datetime


class CampaignCreate(BaseModel):
    post_id: int = Field(gt=0)


class CampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    created_at: datetime


class VariantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    platform: Platform
    caption: str
    status: VariantStatus
    created_at: datetime


class VariantEdit(BaseModel):
    caption: str = Field(
        min_length=1,
        max_length=10000
    )


class ValidationRequest(BaseModel):
    platform: Platform
    caption: str = Field(max_length=10000)


class ValidationResponse(BaseModel):
    valid: bool
    errors: list[str]
    character_count: int
    hashtag_count: int
