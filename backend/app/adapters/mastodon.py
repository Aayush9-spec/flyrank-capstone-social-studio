from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

import httpx

from app.adapters.base import (
    SocialPublisher,
    PublishResult
)

from app.adapters.errors import (
    PermanentPublishError,
    PublisherConfigurationError,
    RetryablePublishError,
    RateLimitError,
    UncertainPublishError
)


def parse_retry_after(headers):
    value = headers.get("Retry-After")

    if value:
        try:
            return max(0.0, float(value))
        except ValueError:
            try:
                retry_time = parsedate_to_datetime(value)

                if retry_time.tzinfo is None:
                    retry_time = retry_time.replace(
                        tzinfo=timezone.utc
                    )

                return max(
                    0.0,
                    (
                        retry_time
                        - datetime.now(timezone.utc)
                    ).total_seconds()
                )
            except (ValueError, TypeError, OverflowError):
                pass

    reset = headers.get("X-RateLimit-Reset")

    if reset:
        try:
            reset_time = datetime.fromisoformat(
                reset.replace("Z", "+00:00")
            )

            if reset_time.tzinfo is None:
                reset_time = reset_time.replace(
                    tzinfo=timezone.utc
                )

            return max(
                0.0,
                (
                    reset_time
                    - datetime.now(timezone.utc)
                ).total_seconds()
            )
        except ValueError:
            pass

    return 60.0


class MastodonPublisher(SocialPublisher):

    def __init__(
        self,
        base_url: str,
        access_token: str,
        visibility: str = "unlisted",
        timeout: float = 15.0,
        transport=None
    ):
        self.base_url = base_url.rstrip("/")
        self.access_token = access_token
        self.visibility = visibility
        self.timeout = timeout
        self.transport = transport

        self.validate_configuration()

    def validate_configuration(self):
        parsed = urlsplit(self.base_url)

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
            or parsed.path
        ):
            raise PublisherConfigurationError(
                "A valid HTTPS Mastodon server URL is required."
            )

        if not self.access_token.strip():
            raise PublisherConfigurationError(
                "Mastodon access token is missing."
            )

        if self.visibility not in (
            "public",
            "unlisted",
            "private"
        ):
            raise PublisherConfigurationError(
                "Unsupported Mastodon visibility."
            )

        if self.timeout <= 0:
            raise PublisherConfigurationError(
                "Publishing timeout must be positive."
            )

    async def publish(
        self,
        text: str,
        target: str,
        idempotency_key: str
    ) -> PublishResult:

        if target != "mastodon":
            raise PermanentPublishError(
                "Incorrect target for Mastodon adapter."
            )

        if not text.strip():
            raise PermanentPublishError(
                "Publishing text cannot be empty."
            )

        if not idempotency_key.strip():
            raise PermanentPublishError(
                "Idempotency key is required."
            )

        headers = {
            "Authorization": (
                f"Bearer {self.access_token}"
            ),
            "Idempotency-Key": idempotency_key,
            "Accept": "application/json"
        }

        payload = {
            "status": text,
            "visibility": self.visibility
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                transport=self.transport,
                follow_redirects=False,
                trust_env=False
            ) as client:

                response = await client.post(
                    f"{self.base_url}/api/v1/statuses",
                    headers=headers,
                    data=payload
                )

        except (
            httpx.ConnectError,
            httpx.ConnectTimeout,
            httpx.PoolTimeout
        ):
            raise RetryablePublishError(
                "Could not connect to Mastodon."
            ) from None

        except httpx.RequestError:
            raise UncertainPublishError(
                "Mastodon publishing outcome is unknown."
            ) from None

        status = response.status_code

        if status == 429:
            raise RateLimitError(
                "Mastodon rate limit exceeded.",
                status_code=status,
                retry_after=parse_retry_after(
                    response.headers
                )
            )

        if status >= 500 or status == 408:
            raise UncertainPublishError(
                "Mastodon returned an uncertain server response.",
                status_code=status
            )

        if status in (401, 403):
            raise PermanentPublishError(
                "Mastodon authentication or permission failed.",
                status_code=status
            )

        if not 200 <= status < 300:
            raise PermanentPublishError(
                f"Mastodon rejected the request: HTTP {status}.",
                status_code=status
            )

        try:
            result = response.json()

            external_id = result["id"]

            if not isinstance(external_id, str):
                raise ValueError("Invalid external ID.")

            if not external_id.strip():
                raise ValueError("Empty external ID.")

            live_url = result.get("url")

            if live_url is not None:
                if not isinstance(live_url, str):
                    raise ValueError("Invalid live URL.")

                parsed_url = urlsplit(live_url)

                if (
                    parsed_url.scheme != "https"
                    or not parsed_url.hostname
                ):
                    raise ValueError("Invalid live URL.")

        except (ValueError, KeyError, TypeError, AttributeError):
            raise UncertainPublishError(
                "Mastodon returned an invalid success response."
            ) from None

        return PublishResult(
            external_id=external_id,
            live_url=live_url
        )
