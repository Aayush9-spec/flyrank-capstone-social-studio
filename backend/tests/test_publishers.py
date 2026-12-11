import asyncio

from types import SimpleNamespace
from urllib.parse import parse_qs

import httpx
import pytest

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models.entities import MockPost

from app.adapters.base import (
    SocialPublisher,
    PublishResult
)

from app.adapters.mastodon import MastodonPublisher

from app.adapters.mock import (
    MockXPublisher,
    MockLinkedInPublisher,
    MockMastodonPublisher
)

from app.adapters.factory import (
    get_publisher,
    get_configured_publisher
)

from app.adapters.errors import (
    PermanentPublishError,
    PublisherConfigurationError,
    RetryablePublishError,
    RateLimitError,
    UncertainPublishError,
    IdempotencyConflictError
)

from test_content import client


@pytest.fixture
def mock_sessions():

    engine = create_engine(
        "sqlite://",
        connect_args={
            "check_same_thread": False
        },
        poolclass=StaticPool
    )

    Base.metadata.create_all(engine)

    sessions = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    try:
        yield sessions

    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


def config(mode="mastodon"):

    return SimpleNamespace(
        PUBLISHER_ADAPTER=mode,
        MASTODON_BASE_URL="https://example.test",
        MASTODON_ACCESS_TOKEN="test-token",
        MASTODON_VISIBILITY="unlisted",
        PUBLISH_TIMEOUT_SECONDS=5
    )


def mastodon_adapter(handler):

    return MastodonPublisher(
        base_url="https://example.test",
        access_token="test-token",
        transport=httpx.MockTransport(handler)
    )


def run_publish(
    publisher,
    target="mastodon",
    caption="Test article. #Tech",
    key="test-key"
):

    return asyncio.run(
        publisher.publish(
            text=caption,
            target=target,
            idempotency_key=key
        )
    )


def test_mastodon_factory():

    publisher = get_publisher(
        "mastodon",
        config=config()
    )

    assert isinstance(
        publisher,
        MastodonPublisher
    )

    assert isinstance(
        publisher,
        SocialPublisher
    )


def test_mock_x_factory():

    publisher = get_publisher("mock_x")

    assert isinstance(
        publisher,
        MockXPublisher
    )


def test_mock_linkedin_factory():

    publisher = get_publisher(
        "mock_linkedin"
    )

    assert isinstance(
        publisher,
        MockLinkedInPublisher
    )


def test_configuration_switch():

    real = get_configured_publisher(
        "mastodon",
        config=config("mastodon")
    )

    mock = get_configured_publisher(
        "mastodon",
        config=config("mock")
    )

    assert isinstance(
        real,
        MastodonPublisher
    )

    assert isinstance(
        mock,
        MockMastodonPublisher
    )


def test_unknown_adapter():

    with pytest.raises(
        PublisherConfigurationError
    ):
        get_publisher("unsupported")


def test_missing_mastodon_token():

    with pytest.raises(
        PublisherConfigurationError
    ):
        MastodonPublisher(
            base_url="https://example.test",
            access_token=""
        )


def test_insecure_mastodon_url():

    with pytest.raises(
        PublisherConfigurationError
    ):
        MastodonPublisher(
            base_url="http://example.test",
            access_token="test-token"
        )


def test_mastodon_success():

    def handler(request):

        assert request.method == "POST"

        assert request.url.path == (
            "/api/v1/statuses"
        )

        assert request.headers[
            "Authorization"
        ] == "Bearer test-token"

        assert request.headers[
            "Idempotency-Key"
        ] == "test-key"

        form = parse_qs(
            request.content.decode()
        )

        assert form["status"] == [
            "Test article. #Tech"
        ]

        assert form["visibility"] == [
            "unlisted"
        ]

        return httpx.Response(
            200,
            json={
                "id": "12345",
                "url": (
                    "https://example.test/@test/12345"
                )
            }
        )

    result = run_publish(
        mastodon_adapter(handler)
    )

    assert isinstance(
        result,
        PublishResult
    )

    assert result.external_id == "12345"

    assert result.live_url == (
        "https://example.test/@test/12345"
    )


def test_mastodon_idempotency_header():

    received_keys = []

    def handler(request):

        received_keys.append(
            request.headers["Idempotency-Key"]
        )

        return httpx.Response(
            200,
            json={
                "id": "12345",
                "url": (
                    "https://example.test/@test/12345"
                )
            }
        )

    publisher = mastodon_adapter(handler)

    run_publish(publisher)
    run_publish(publisher)

    assert received_keys == [
        "test-key",
        "test-key"
    ]


def test_mastodon_authentication_error():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(401)
    )

    with pytest.raises(
        PermanentPublishError
    ) as error:
        run_publish(publisher)

    assert error.value.status_code == 401


def test_mastodon_permission_error():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(403)
    )

    with pytest.raises(
        PermanentPublishError
    ):
        run_publish(publisher)


def test_mastodon_invalid_content():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(422)
    )

    with pytest.raises(
        PermanentPublishError
    ):
        run_publish(publisher)


def test_mastodon_rate_limit():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(
            429,
            headers={
                "Retry-After": "30"
            }
        )
    )

    with pytest.raises(
        RateLimitError
    ) as error:
        run_publish(publisher)

    assert error.value.retry_after == 30


def test_mastodon_rate_limit_fallback():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(429)
    )

    with pytest.raises(
        RateLimitError
    ) as error:
        run_publish(publisher)

    assert error.value.retry_after == 60


def test_mastodon_server_error():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(503)
    )

    with pytest.raises(
        UncertainPublishError
    ):
        run_publish(publisher)


def test_mastodon_read_timeout():

    def handler(request):
        raise httpx.ReadTimeout(
            "Timeout",
            request=request
        )

    publisher = mastodon_adapter(handler)

    with pytest.raises(
        UncertainPublishError
    ):
        run_publish(publisher)


def test_mastodon_connection_error():

    def handler(request):
        raise httpx.ConnectError(
            "Connection failed",
            request=request
        )

    publisher = mastodon_adapter(handler)

    with pytest.raises(
        RetryablePublishError
    ):
        run_publish(publisher)


def test_mastodon_invalid_success_response():

    publisher = mastodon_adapter(
        lambda request: httpx.Response(
            200,
            json={"unexpected": "response"}
        )
    )

    with pytest.raises(
        UncertainPublishError
    ):
        run_publish(publisher)


def test_mock_x_persistence(mock_sessions):

    publisher = MockXPublisher(
        session_factory=mock_sessions
    )

    result = run_publish(
        publisher,
        target="mock_x"
    )

    with mock_sessions() as db:

        post = db.scalar(
            select(MockPost)
        )

        assert post.platform == "mock_x"

        assert post.caption == (
            "Test article. #Tech"
        )

        assert post.idempotency_key == (
            "test-key"
        )

        assert result.external_id == (
            f"mock_x-{post.id}"
        )


def test_mock_linkedin_persistence(mock_sessions):

    publisher = MockLinkedInPublisher(
        session_factory=mock_sessions
    )

    result = run_publish(
        publisher,
        target="mock_linkedin"
    )

    assert result.external_id.startswith(
        "mock_linkedin-"
    )

    with mock_sessions() as db:

        post = db.scalar(
            select(MockPost)
        )

        assert post.platform == (
            "mock_linkedin"
        )


def test_mock_duplicate_prevention(mock_sessions):

    first_publisher = MockXPublisher(
        session_factory=mock_sessions
    )

    second_publisher = MockXPublisher(
        session_factory=mock_sessions
    )

    first = run_publish(
        first_publisher,
        target="mock_x"
    )

    second = run_publish(
        second_publisher,
        target="mock_x"
    )

    assert first == second

    with mock_sessions() as db:

        count = db.scalar(
            select(func.count()).select_from(
                MockPost
            )
        )

        assert count == 1


def test_mock_idempotency_conflict(mock_sessions):

    publisher = MockXPublisher(
        session_factory=mock_sessions
    )

    run_publish(
        publisher,
        target="mock_x"
    )

    with pytest.raises(
        IdempotencyConflictError
    ):
        run_publish(
            publisher,
            target="mock_x",
            caption="Different content."
        )


def test_mock_empty_caption(mock_sessions):

    publisher = MockXPublisher(
        session_factory=mock_sessions
    )

    with pytest.raises(
        PermanentPublishError
    ):
        run_publish(
            publisher,
            target="mock_x",
            caption=""
        )


def test_publishers_endpoint(client):

    response = client.get(
        "/api/publishers"
    )

    assert response.status_code == 200

    publishers = response.json()

    assert len(publishers) == 3

    platforms = {
        item["platform"]
        for item in publishers
    }

    assert platforms == {
        "mastodon",
        "mock_x",
        "mock_linkedin"
    }


def test_missing_mock_post(client):

    response = client.get(
        "/api/mock-posts/999"
    )

    assert response.status_code == 404
