
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class PublishResult:
    external_id: str
    live_url: str | None = None


class SocialPublisher(ABC):

    @abstractmethod
    async def publish(
        self,
        text: str,
        target: str,
        idempotency_key: str
    ) -> PublishResult:
        """Publish content through a platform adapter."""
        raise NotImplementedError
