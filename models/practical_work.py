
from dataclasses import dataclass


@dataclass
class PracticalWork:
    """Представляет практическую работу."""

    title: str
    description: str | None = None
    id: int | None = None
