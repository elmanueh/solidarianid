class DomainError(Exception):
    """Base class for domain-level exceptions."""


class EntityNotFoundError(DomainError):
    def __init__(self, entity_name: str, entity_id: str) -> None:
        super().__init__(f"{entity_name} with id '{entity_id}' was not found")


class SummarizationError(DomainError):
    """Raised when the summary generation fails."""


class ValidationError(DomainError):
    """Raised when a domain validation rule is broken."""
