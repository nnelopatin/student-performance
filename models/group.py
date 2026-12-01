
from dataclasses import dataclass


@dataclass
class Group:
    """Представляет учебную группу."""

    admission_year: int
    group_number: str
    subgroup_number: str
    id: int | None = None
