
from dataclasses import dataclass

from models.group import Group
from models.student import Student
from repositories.achievement_repository import (
    get_achievements_by_student,
)
from repositories.grade_repository import get_grades_by_student
from repositories.group_repository import get_all_groups
from repositories.student_repository import get_all_students


@dataclass(frozen=True)
class PerformanceRow:
    """Содержит сводную информацию об успеваемости студента."""

    student: Student
    group: Group
    grades: dict[int, int]
    course_result: int
    average_score: float | None
    achievements_count: int


def get_performance_rows(
    admission_year: int | None = None,
    group_id: int | None = None,
    sort_by: str = "full_name",
    descending: bool = False,
) -> list[PerformanceRow]:
    """Формирует строки сводной таблицы успеваемости."""

    valid_sort_options = {
        "full_name",
        "average_score",
        "achievements_count",
        "course_result",
    }

    if sort_by not in valid_sort_options:
        raise ValueError(
            "Неизвестный параметр сортировки. "
            "Допустимые значения: full_name, "
            "average_score, achievements_count."
        )

    groups = get_all_groups()
    groups_by_id = {
        group.id: group
        for group in groups
    }

    if group_id is not None and group_id not in groups_by_id:
        raise ValueError("Выбранная учебная группа не найдена.")

    if (
        group_id is not None
        and admission_year is not None
        and groups_by_id[group_id].admission_year != admission_year
    ):
        raise ValueError(
            "Выбранная группа не относится к указанному году поступления."
        )

    students = get_all_students()
    rows = []

    for student in students:
        group = groups_by_id.get(student.group_id)

        if group is None:
            continue

        if (
            admission_year is not None
            and group.admission_year != admission_year
        ):
            continue

        if group_id is not None and student.group_id != group_id:
            continue

        student_grades = get_grades_by_student(student.id)

        grades = {
            grade.work_id: grade.score
            for grade in student_grades
        }

        # Общая сумма баллов за все практические работы.
        course_result = sum(grades.values())

        if student_grades:
            average_score = round(
                sum(grade.score for grade in student_grades)
                / len(student_grades),
                2,
            )
        else:
            average_score = None

        achievements = get_achievements_by_student(student.id)

        rows.append(
            PerformanceRow(
                student=student,
                group=group,
                grades=grades,
                course_result=course_result,
                average_score=average_score,
                achievements_count=len(achievements),
            )
        )

    if sort_by == "full_name":
        rows.sort(
            key=lambda row: row.student.full_name.casefold(),
            reverse=descending,
        )

    elif sort_by == "achievements_count":
        rows.sort(
            key=lambda row: row.achievements_count,
            reverse=descending,
        )

    elif sort_by == "course_result":
        rows.sort(
            key=lambda row: row.course_result,
            reverse=descending,
        )

    elif sort_by == "average_score":
        # Студенты без оценок всегда остаются в конце.
        graded_rows = [
            row for row in rows
            if row.average_score is not None
        ]

        ungraded_rows = [
            row for row in rows
            if row.average_score is None
        ]

        graded_rows.sort(
            key=lambda row: row.average_score,
            reverse=descending,
        )

        rows = graded_rows + ungraded_rows

    return rows
