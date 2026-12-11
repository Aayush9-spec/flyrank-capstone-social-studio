from datetime import datetime, timezone

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)

from app.models.entities import JobStatus


class ScheduleRequest(BaseModel):
    variant_id: int = Field(gt=0)
    scheduled_at: datetime

    @field_validator("scheduled_at")
    @classmethod
    def validate_scheduled_at(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "scheduled_at must include timezone information."
            )

        value = value.astimezone(timezone.utc)

        if value <= datetime.now(timezone.utc):
            raise ValueError(
                "scheduled_at must be in the future."
            )

        return value


class ScheduledJobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    variant_id: int
    scheduled_at: datetime
    idempotency_key: str
    adapter_name: str
    caption_snapshot: str
    status: JobStatus
    retry_count: int
    next_attempt_at: datetime | None = None
    lease_expires_at: datetime | None = None
    external_id: str | None = None
    live_url: str | None = None

    @field_validator("scheduled_at", mode="after")
    @classmethod
    def normalize_timezone(cls, value):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)
