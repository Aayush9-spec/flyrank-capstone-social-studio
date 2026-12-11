import asyncio

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models.entities import MockPost

from app.adapters.base import (
    SocialPublisher,
    PublishResult
)

from app.adapters.errors import (
    PermanentPublishError,
    IdempotencyConflictError
)


class DatabaseMockPublisher(SocialPublisher):

    platform: str

    def __init__(self, session_factory=None):
        self.session_factory = (
            session_factory or SessionLocal
        )

    def existing_result(
        self,
        post,
        text
    ) -> PublishResult:

        if (
            post.platform != self.platform
            or post.caption != text
        ):
            raise IdempotencyConflictError(
                "Idempotency key already belongs to "
                "a different publishing operation."
            )

        return PublishResult(
            external_id=f"{self.platform}-{post.id}",
            live_url=f"/api/mock-posts/{post.id}"
        )

    def persist_post(
        self,
        text,
        idempotency_key
    ) -> PublishResult:

        with self.session_factory() as db:

            query = select(MockPost).where(
                MockPost.idempotency_key
                == idempotency_key
            )

            existing = db.scalar(query)

            if existing is not None:
                return self.existing_result(
                    existing,
                    text
                )

            post = MockPost(
                platform=self.platform,
                caption=text,
                idempotency_key=idempotency_key
            )

            db.add(post)

            try:
                db.commit()

            except IntegrityError:
                db.rollback()

                existing = db.scalar(query)

                if existing is not None:
                    return self.existing_result(
                        existing,
                        text
                    )

                raise

            db.refresh(post)

            return self.existing_result(
                post,
                text
            )

    async def publish(
        self,
        text: str,
        target: str,
        idempotency_key: str
    ) -> PublishResult:

        if target != self.platform:
            raise PermanentPublishError(
                "Incorrect target for mock adapter."
            )

        if not text.strip():
            raise PermanentPublishError(
                "Publishing text cannot be empty."
            )

        if not idempotency_key.strip():
            raise PermanentPublishError(
                "Idempotency key is required."
            )

        if len(idempotency_key) > 128:
            raise PermanentPublishError(
                "Idempotency key exceeds maximum length."
            )

        return await asyncio.to_thread(
            self.persist_post,
            text,
            idempotency_key
        )


class MockXPublisher(DatabaseMockPublisher):
    platform = "mock_x"


class MockLinkedInPublisher(DatabaseMockPublisher):
    platform = "mock_linkedin"


class MockMastodonPublisher(DatabaseMockPublisher):
    platform = "mastodon"
