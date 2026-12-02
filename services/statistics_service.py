
from dataclasses import dataclass

from models.student import Student
from repositories.achievement_repository import (
    get_achievements_by_student,
)
from repositories.grade_repository import get_grades_by_student
from repositories.student_repository import (
    get_all_students,
    get_student_by_id,
)


@dataclass(frozen=True)
class StudentStatistics:
    """Содержит статистику успеваемости студента."""

    student: Student
    average_score: float | None
    achievements_count: int


def get_student_statistics(
    student_id: int,
) -> StudentStatistics | None:
    """Возвращает статистику конкретного студента."""

    student = get_student_by_id(student_id)

    if student is None:
        return None

    grades = get_grades_by_student(student_id)
    achievements = get_achievements_by_student(student_id)

    if grades:
        average_score = round(
            sum(grade.score for grade in grades) / len(grades),
            2,
        )
    else:
        average_score = None

    return StudentStatistics(
        student=student,
        average_score=average_score,
        achievements_count=len(achievements),
    )


def get_all_student_statistics() -> list[StudentStatistics]:
    """Возвращает статистику всех студентов."""

    students = get_all_students()
    statistics = []

    for student in students:
        student_statistics = get_student_statistics(student.id)

        if student_statistics is not None:
            statistics.append(student_statistics)

    return statistics


def get_sorted_student_statistics(
    sort_by: str,
    descending: bool = False,
) -> list[StudentStatistics]:
    """Сортирует статистику студентов по выбранному показателю."""

    statistics = get_all_student_statistics()

    if sort_by == "full_name":
        return sorted(
            statistics,
            key=lambda item: item.student.full_name.casefold(),
            reverse=descending,
        )

    if sort_by == "achievements_count":
        return sorted(
            statistics,
            key=lambda item: item.achievements_count,
            reverse=descending,
        )

    if sort_by == "average_score":
        # Студенты без оценок всегда остаются в конце списка.
        graded_students = [
            item
            for item in statistics
            if item.average_score is not None
        ]

        ungraded_students = [
            item
            for item in statistics
            if item.average_score is None
        ]

        graded_students.sort(
            key=lambda item: item.average_score,
            reverse=descending,
        )

        return graded_students + ungraded_students

    raise ValueError(
        "Неизвестный параметр сортировки. "
        "Допустимые значения: full_name, "
        "average_score, achievements_count."
    )
