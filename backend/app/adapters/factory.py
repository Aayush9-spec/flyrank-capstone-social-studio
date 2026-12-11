from app.config import settings

from app.adapters.base import SocialPublisher

from app.adapters.errors import (
    PublisherConfigurationError
)

from app.adapters.mastodon import MastodonPublisher

from app.adapters.mock import (
    MockXPublisher,
    MockLinkedInPublisher,
    MockMastodonPublisher
)


def get_publisher(
    adapter_name: str,
    *,
    config=None,
    session_factory=None,
    transport=None
) -> SocialPublisher:

    config = config or settings

    if adapter_name == "mastodon":
        return MastodonPublisher(
            base_url=config.MASTODON_BASE_URL,
            access_token=config.MASTODON_ACCESS_TOKEN,
            visibility=config.MASTODON_VISIBILITY,
            timeout=config.PUBLISH_TIMEOUT_SECONDS,
            transport=transport
        )

    if adapter_name == "mock_x":
        return MockXPublisher(
            session_factory=session_factory
        )

    if adapter_name == "mock_linkedin":
        return MockLinkedInPublisher(
            session_factory=session_factory
        )

    if adapter_name == "mock":
        return MockMastodonPublisher(
            session_factory=session_factory
        )

    raise PublisherConfigurationError(
        f"Unsupported publisher adapter: {adapter_name}"
    )


def get_configured_publisher(
    platform: str,
    *,
    config=None,
    session_factory=None,
    transport=None
) -> SocialPublisher:

    config = config or settings

    if platform == "mastodon":
        adapter_name = config.PUBLISHER_ADAPTER

        if adapter_name not in ("mastodon", "mock"):
            raise PublisherConfigurationError(
                "Invalid Mastodon publisher configuration."
            )

    elif platform in ("mock_x", "mock_linkedin"):
        adapter_name = platform

    else:
        raise PublisherConfigurationError(
            f"Unsupported platform: {platform}"
        )

    return get_publisher(
        adapter_name,
        config=config,
        session_factory=session_factory,
        transport=transport
    )
