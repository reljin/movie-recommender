from typing import Any


class DTOValidationError(ValueError):
    """Raised when incoming request DTO validation fails."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ConflictError(Exception):
    """Raised when a resource conflicts with an existing record."""

    def __init__(self, message: str, item: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.item = item
        self.status_code = 409


class NotFoundError(Exception):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message
        self.status_code = 404
