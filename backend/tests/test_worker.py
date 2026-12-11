import asyncio

from datetime import (
    datetime,
    timedelta,
    timezone
)

import pytest

from sqlalchemy import (
    create_engine,
    select,
    func
)

from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base

from app.models.entities import (
    Post,
    Campaign,
    Variant,
    Platform,
    VariantStatus,
    ScheduledJob,
    PublishAttempt,
    MockPost,
    JobStatus
)

from app.adapters.base import PublishResult

from app.adapters.mock import MockXPublisher

from app.adapters.errors import (
    RetryablePublishError,
    PermanentPublishError,
    RateLimitError,
    UncertainPublishError
)

from app.repositories.jobs import (
    claim_next_job,
    finish_attempt,
    as_utc
)

from app.services.execution import execute_job

from app.services.retry import (
    calculate_retry_delay
)

from app.workers.publisher_worker import (
    process_once
)

from test_content import client
from test_review import create_variant


@pytest.fixture
def sessions(tmp_path, monkeypatch):

    engine = create_engine(
        f"sqlite:///{tmp_path / 'worker.db'}",
        connect_args={
            "check_same_thread": False
        }
    )

    Base.metadata.create_all(engine)

    monkeypatch.setattr(
        settings,
        "MAX_PUBLISH_RETRIES",
        3
    )

    monkeypatch.setattr(
        settings,
        "WORKER_LEASE_SECONDS",
        90
    )

    monkeypatch.setattr(
        settings,
        "RETRY_BASE_SECONDS",
        10
    )

    monkeypatch.setattr(
        settings,
        "RETRY_MAX_SECONDS",
        300
    )

    monkeypatch.setattr(
        settings,
        "REAL_RECOVERY_WINDOW_SECONDS",
        600
    )

    factory = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    try:
        yield factory

    finally:
        engine.dispose()


def now():

    return datetime.now(timezone.utc)


def create_job(
    sessions,
    *,
    future=False,
    adapter="mock_x",
    approved=True
):

    with sessions() as db:

        post = Post(
            title="Worker test",
            content=(
                "Durable scheduling and "
                "reliable backend engineering."
            )
        )

        db.add(post)
        db.flush()

        campaign = Campaign(
            post_id=post.id
        )

        db.add(campaign)
        db.flush()

        variant = Variant(
            campaign_id=campaign.id,
            platform=(
                Platform.MASTODON
                if adapter == "mastodon"
                else Platform.X
            ),
            caption="Worker test. #Tech",
            status=(
                VariantStatus.APPROVED
                if approved
                else VariantStatus.DRAFT
            )
        )

        db.add(variant)
        db.flush()

        scheduled_at = (
            now() + timedelta(minutes=10)
            if future
            else now() - timedelta(seconds=1)
        )

        job = ScheduledJob(
            variant_id=variant.id,
            scheduled_at=scheduled_at,
            idempotency_key=(
                f"worker-test-{variant.id}"
            ),
            adapter_name=adapter,
            caption_snapshot=variant.caption,
            status=JobStatus.PENDING,
            retry_count=0
        )

        db.add(job)
        db.commit()

        return job.id


def read_job(sessions, job_id):

    with sessions() as db:

        return db.get(
            ScheduledJob,
            job_id
        )


def attempts(sessions, job_id):

    with sessions() as db:

        return list(
            db.scalars(
                select(PublishAttempt)
                .where(
                    PublishAttempt.job_id == job_id
                )
                .order_by(
                    PublishAttempt.attempt_number
                )
            ).all()
        )


class FakePublisher:

    def __init__(self, error=None):
        self.error = error

    async def publish(self, **kwargs):

        if self.error is not None:
            raise self.error

        return PublishResult(
            external_id="external-test-id",
            live_url="https://example.test/post/1"
        )


def factory_for(error=None):

    def factory(*args, **kwargs):

        return FakePublisher(error)

    return factory


def execute(
    sessions,
    claim,
    error=None
):

    return asyncio.run(
        execute_job(
            claim,
            sessions,
            factory_for(error)
        )
    )


def test_future_job_not_claimed(sessions):

    create_job(
        sessions,
        future=True
    )

    assert claim_next_job(
        sessions
    ) is None


def test_due_job_claimed(sessions):

    job_id = create_job(sessions)

    claim = claim_next_job(sessions)

    assert claim.job_id == job_id

    job = read_job(
        sessions,
        job_id
    )

    assert job.status == JobStatus.PROCESSING
    assert job.lease_expires_at is not None


def test_claim_creates_attempt(sessions):

    job_id = create_job(sessions)

    claim_next_job(sessions)

    history = attempts(
        sessions,
        job_id
    )

    assert len(history) == 1
    assert history[0].result == "started"
    assert history[0].attempt_number == 1


def test_active_job_not_claimed_twice(sessions):

    create_job(sessions)

    first = claim_next_job(sessions)
    second = claim_next_job(sessions)

    assert first is not None
    assert second is None


def test_successful_publication(sessions):

    job_id = create_job(sessions)

    claim = claim_next_job(sessions)

    execute(
        sessions,
        claim
    )

    job = read_job(
        sessions,
        job_id
    )

    assert job.status == JobStatus.PUBLISHED
    assert job.external_id == "external-test-id"
    assert job.live_url is not None
    assert job.lease_expires_at is None


def test_variant_marked_published(sessions):

    job_id = create_job(sessions)

    claim = claim_next_job(sessions)

    execute(sessions, claim)

    with sessions() as db:

        job = db.get(
            ScheduledJob,
            job_id
        )

        variant = db.get(
            Variant,
            job.variant_id
        )

        assert (
            variant.status
            == VariantStatus.PUBLISHED
        )


def test_success_attempt_history(sessions):

    job_id = create_job(sessions)

    execute(
        sessions,
        claim_next_job(sessions)
    )

    history = attempts(
        sessions,
        job_id
    )

    assert history[0].result == "success"


def test_permanent_failure(sessions):

    job_id = create_job(sessions)

    execute(
        sessions,
        claim_next_job(sessions),
        PermanentPublishError(
            "Invalid credentials."
        )
    )

    assert (
        read_job(sessions, job_id).status
        == JobStatus.FAILED
    )

    assert (
        attempts(sessions, job_id)[0].result
        == "failed"
    )


def test_retryable_failure(sessions):

    job_id = create_job(sessions)

    execute(
        sessions,
        claim_next_job(sessions),
        RetryablePublishError(
            "Connection failed."
        )
    )

    job = read_job(
        sessions,
        job_id
    )

    assert job.status == JobStatus.RETRYING
    assert job.retry_count == 1
    assert job.next_attempt_at is not None


def test_retry_not_claimed_early(sessions):

    create_job(sessions)

    execute(
        sessions,
        claim_next_job(sessions),
        RetryablePublishError(
            "Temporary failure."
        )
    )

    assert claim_next_job(
        sessions
    ) is None


def test_rate_limit_respected(sessions):

    job_id = create_job(sessions)

    before = now()

    execute(
        sessions,
        claim_next_job(sessions),
        RateLimitError(
            "Rate limited.",
            retry_after=120
        )
    )

    job = read_job(
        sessions,
        job_id
    )

    delay = (
        as_utc(job.next_attempt_at)
        - before
    ).total_seconds()

    assert delay >= 120
    assert job.status == JobStatus.RETRYING


def test_retry_limit(sessions):

    job_id = create_job(sessions)

    for number in range(4):

        claim = claim_next_job(sessions)

        assert claim is not None

        execute(
            sessions,
            claim,
            RetryablePublishError(
                "Connection failed."
            )
        )

        with sessions() as db:

            job = db.get(
                ScheduledJob,
                job_id
            )

            if job.status == JobStatus.RETRYING:

                job.next_attempt_at = (
                    now()
                    - timedelta(seconds=1)
                )

                db.commit()

    job = read_job(
        sessions,
        job_id
    )

    assert job.status == JobStatus.FAILED

    assert len(
        attempts(sessions, job_id)
    ) == 4


def test_expired_lease_recovered(sessions):

    job_id = create_job(sessions)

    first = claim_next_job(sessions)

    second = claim_next_job(
        sessions,
        now=now() + timedelta(seconds=91)
    )

    assert second.job_id == job_id

    assert (
        second.attempt_number
        == first.attempt_number + 1
    )


def test_recovery_preserves_key(sessions):

    create_job(sessions)

    first = claim_next_job(sessions)

    second = claim_next_job(
        sessions,
        now=now() + timedelta(seconds=91)
    )

    assert (
        first.idempotency_key
        == second.idempotency_key
    )


def test_interrupted_attempt_recorded(sessions):

    job_id = create_job(sessions)

    claim_next_job(sessions)

    claim_next_job(
        sessions,
        now=now() + timedelta(seconds=91)
    )

    history = attempts(
        sessions,
        job_id
    )

    assert history[0].result == "interrupted"
    assert history[1].result == "started"


def test_stale_worker_cannot_finalize(sessions):

    job_id = create_job(sessions)

    first = claim_next_job(sessions)

    second = claim_next_job(
        sessions,
        now=now() + timedelta(seconds=91)
    )

    updated = finish_attempt(
        sessions,
        first,
        result="success",
        status=JobStatus.PUBLISHED,
        external_id="stale-result"
    )

    assert updated is False

    updated = finish_attempt(
        sessions,
        second,
        result="success",
        status=JobStatus.PUBLISHED,
        external_id="current-result"
    )

    assert updated is True

    assert (
        read_job(sessions, job_id).external_id
        == "current-result"
    )


def test_real_recovery_window_expires(sessions):

    job_id = create_job(
        sessions,
        adapter="mastodon"
    )

    claim_next_job(sessions)

    claim = claim_next_job(
        sessions,
        now=now() + timedelta(seconds=601)
    )

    assert claim is None

    assert (
        read_job(sessions, job_id).status
        == JobStatus.UNCERTAIN
    )


def test_uncertain_error_retried(sessions):

    job_id = create_job(
        sessions,
        adapter="mastodon"
    )

    execute(
        sessions,
        claim_next_job(sessions),
        UncertainPublishError(
            "Unknown outcome."
        )
    )

    assert (
        read_job(sessions, job_id).status
        == JobStatus.RETRYING
    )

    assert (
        attempts(sessions, job_id)[0].result
        == "uncertain"
    )


def test_unapproved_job_not_published(sessions):

    job_id = create_job(
        sessions,
        approved=False
    )

    assert claim_next_job(
        sessions
    ) is None

    assert (
        read_job(sessions, job_id).status
        == JobStatus.FAILED
    )


def test_mock_crash_recovery_no_duplicate(sessions):

    job_id = create_job(sessions)

    first = claim_next_job(sessions)

    publisher = MockXPublisher(
        session_factory=sessions
    )

    original = asyncio.run(
        publisher.publish(
            text=first.caption,
            target=first.platform,
            idempotency_key=first.idempotency_key
        )
    )

    # External publication succeeded,
    # but local completion was not recorded.

    recovered = claim_next_job(
        sessions,
        now=now() + timedelta(seconds=91)
    )

    def mock_factory(*args, **kwargs):

        return MockXPublisher(
            session_factory=sessions
        )

    asyncio.run(
        execute_job(
            recovered,
            sessions,
            mock_factory
        )
    )

    job = read_job(
        sessions,
        job_id
    )

    assert job.status == JobStatus.PUBLISHED

    assert (
        job.external_id
        == original.external_id
    )

    with sessions() as db:

        count = db.scalar(
            select(func.count())
            .select_from(MockPost)
        )

        assert count == 1


def test_worker_process_once(sessions):

    job_id = create_job(sessions)

    processed = asyncio.run(
        process_once(
            sessions,
            factory_for()
        )
    )

    assert processed is True

    assert (
        read_job(sessions, job_id).status
        == JobStatus.PUBLISHED
    )


def test_exponential_backoff(sessions):

    assert calculate_retry_delay(1) == 10
    assert calculate_retry_delay(2) == 20
    assert calculate_retry_delay(3) == 40
    assert calculate_retry_delay(10) == 300


def test_history_endpoint(client):

    response = client.get(
        "/api/publish-attempts"
    )

    assert response.status_code == 200
    assert response.json() == []


def test_missing_job_history(client):

    response = client.get(
        "/api/jobs/999/attempts"
    )

    assert response.status_code == 404


def test_cancel_pending_job(client):

    variant = create_variant(client)

    response = client.post(
        f"/api/variants/{variant['id']}/approve"
    )

    assert response.status_code == 200

    scheduled_at = (
        now() + timedelta(minutes=10)
    ).isoformat()

    response = client.post(
        "/api/schedule",
        json={
            "variant_id": variant["id"],
            "scheduled_at": scheduled_at
        }
    )

    assert response.status_code == 201

    job_id = response.json()["id"]

    response = client.post(
        f"/api/jobs/{job_id}/cancel"
    )

    assert response.status_code == 200

    assert (
        response.json()["status"]
        == "cancelled"
    )
