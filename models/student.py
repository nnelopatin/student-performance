
from dataclasses import dataclass


@dataclass
class Student:
    """Представляет студента."""

    full_name: str
    group_id: int
    study_form: str
    vk_url: str | None = None
    git_url: str | None = None
    id: int | None = None
