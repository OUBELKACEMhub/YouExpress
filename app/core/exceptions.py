class YouExpressError(Exception):
    """Base exception for YouExpress application errors."""

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: object | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or self.__class__.__name__
        self.details = details


class NotFoundError(YouExpressError):
    """Raised when a requested resource does not exist."""


class BusinessRuleError(YouExpressError):
    """Raised when an operation violates a business rule."""


class InvalidStatusTransition(BusinessRuleError):
    """Raised when a parcel status transition is not allowed."""


class ServiceUnavailableError(YouExpressError):
    """Raised when a required service or model is unavailable."""