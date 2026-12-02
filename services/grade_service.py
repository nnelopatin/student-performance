
from models.grade import Grade
from repositories.grade_repository import (
    add_grade as repository_add_grade,
    get_grade_by_id,
    get_grades_by_student,
    update_grade as repository_update_grade,
)


def _validate_score(score: int) -> None:
    """Проверяет корректность оценки."""

    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("Оценка должна быть целым числом.")

    if not 0 <= score <= 100:
        raise ValueError("Оценка должна находиться от 0 до 100.")


def create_grade(grade: Grade) -> int:
    """Проверяет и сохраняет новую оценку."""

    _validate_score(grade.score)

    return repository_add_grade(grade)


def update_grade_score(grade_id: int, new_score: int) -> bool:
    """Проверяет и изменяет существующую оценку."""

    _validate_score(new_score)

    current_grade = get_grade_by_id(grade_id)

    if current_grade is None:
        return False

    updated_grade = Grade(
        id=current_grade.id,
        student_id=current_grade.student_id,
        work_id=current_grade.work_id,
        score=new_score,
        submitted_at=current_grade.submitted_at,
    )

    return repository_update_grade(updated_grade)


def calculate_average_score(student_id: int) -> float | None:
    """Вычисляет средний балл студента."""

    grades = get_grades_by_student(student_id)

    if not grades:
        return None

    total_score = sum(grade.score for grade in grades)

    return total_score / len(grades)
