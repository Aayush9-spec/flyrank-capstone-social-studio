class PublisherError(Exception):

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None
    ):
        super().__init__(message)
        self.status_code = status_code


class PermanentPublishError(PublisherError):
    pass


class PublisherConfigurationError(PermanentPublishError):
    pass


class IdempotencyConflictError(PermanentPublishError):
    pass


class RetryablePublishError(PublisherError):

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        retry_after: float | None = None
    ):
        super().__init__(
            message,
            status_code=status_code
        )

        self.retry_after = retry_after


class RateLimitError(RetryablePublishError):
    pass


class UncertainPublishError(PublisherError):
    pass
