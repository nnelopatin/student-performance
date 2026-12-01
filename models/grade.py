
from dataclasses import dataclass


@dataclass
class Grade:
    """Представляет оценку студента за практическую работу."""

    student_id: int
    work_id: int
    score: int
    submitted_at: str | None = None
    id: int | None = None
