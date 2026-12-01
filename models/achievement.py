
from dataclasses import dataclass


@dataclass
class Achievement:
    """Представляет достижение студента."""

    student_id: int
    title: str
    description: str | None = None
    created_at: str | None = None
    id: int | None = None
