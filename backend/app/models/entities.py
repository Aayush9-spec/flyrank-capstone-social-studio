
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Index,
    Enum as SAEnum
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Platform(str, Enum):
    MASTODON = "mastodon"
    X = "mock_x"
    LINKEDIN = "mock_linkedin"


class VariantStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    REJECTED = "rejected"
    PUBLISHED = "published"


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    RETRYING = "retrying"
    PUBLISHED = "published"
    FAILED = "failed"
    UNCERTAIN = "uncertain"
    CANCELLED = "cancelled"


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(300)
    )

    content: Mapped[str] = mapped_column(Text)

    source_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    post_id: Mapped[int] = mapped_column(
        ForeignKey("posts.id"),
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )


class Variant(Base):
    __tablename__ = "variants"

    __table_args__ = (
        UniqueConstraint(
            "campaign_id",
            "platform",
            name="uq_campaign_platform"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id"),
        index=True
    )

    platform: Mapped[Platform] = mapped_column(
        SAEnum(
            Platform,
            native_enum=False,
            create_constraint=True,
            values_callable=lambda x: [e.value for e in x]
        )
    )

    caption: Mapped[str] = mapped_column(Text)

    status: Mapped[VariantStatus] = mapped_column(
        SAEnum(
            VariantStatus,
            native_enum=False,
            create_constraint=True,
            values_callable=lambda x: [e.value for e in x]
        ),
        default=VariantStatus.DRAFT
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )


class ScheduledJob(Base):
    __tablename__ = "scheduled_jobs"

    __table_args__ = (
        UniqueConstraint(
            "variant_id",
            "scheduled_at",
            name="uq_variant_slot"
        ),
        Index(
            "ix_jobs_status_schedule",
            "status",
            "scheduled_at"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    variant_id: Mapped[int] = mapped_column(
        ForeignKey("variants.id"),
        index=True
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    idempotency_key: Mapped[str] = mapped_column(
        String(128),
        unique=True
    )

    adapter_name: Mapped[str] = mapped_column(
        String(50)
    )

    caption_snapshot: Mapped[str] = mapped_column(
        Text
    )

    status: Mapped[JobStatus] = mapped_column(
        SAEnum(
            JobStatus,
            native_enum=False,
            create_constraint=True,
            values_callable=lambda x: [e.value for e in x]
        ),
        default=JobStatus.PENDING
    )

    retry_count: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    next_attempt_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    lease_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    external_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    live_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )


class PublishAttempt(Base):
    __tablename__ = "publish_attempts"

    __table_args__ = (
        UniqueConstraint(
            "job_id",
            "attempt_number",
            name="uq_job_attempt"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    job_id: Mapped[int] = mapped_column(
        ForeignKey("scheduled_jobs.id"),
        index=True
    )

    attempt_number: Mapped[int] = mapped_column(
        Integer
    )

    result: Mapped[str] = mapped_column(
        String(50)
    )

    error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )


class MockPost(Base):
    __tablename__ = "mock_posts"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    platform: Mapped[str] = mapped_column(
        String(50)
    )

    caption: Mapped[str] = mapped_column(Text)

    idempotency_key: Mapped[str] = mapped_column(
        String(128),
        unique=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )
