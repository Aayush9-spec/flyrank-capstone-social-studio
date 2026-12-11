from datetime import datetime, timezone

from pydantic import (
    BaseModel,
    ConfigDict,
    field_validator
)


class PublishAttemptResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    job_id: int
    attempt_number: int
    result: str
    error: str | None = None
    created_at: datetime

    @field_validator("created_at")
    @classmethod
    def normalize_timestamp(cls, value):

        if value.tzinfo is None:
            return value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(
            timezone.utc
        )


class JobCancellationResponse(BaseModel):

    id: int
    status: str
    message: str
