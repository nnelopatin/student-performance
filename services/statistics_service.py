
from dataclasses import dataclass
from models.group import Group

from repositories.achievement_repository import get_all_achievements
from repositories.grade_repository import get_all_grades
from repositories.group_repository import get_all_groups
from repositories.work_repository import get_all_practical_works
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


@dataclass(frozen=True)
class GroupStatistics:
    """Содержит статистику отдельной учебной группы."""

    group: Group
    students_count: int
    grades_count: int
    average_score: float | None
    achievements_count: int


@dataclass(frozen=True)
class OverallStatistics:
    """Содержит общую статистику приложения."""

    students_count: int
    groups_count: int
    works_count: int
    grades_count: int
    achievements_count: int
    average_score: float | None
    group_statistics: list[GroupStatistics]


def get_overall_statistics(
    admission_year: int | None = None,
) -> OverallStatistics:
    """Формирует общую статистику выбранного потока."""

    groups = get_all_groups()

    if admission_year is not None:
        groups = [
            group
            for group in groups
            if group.admission_year == admission_year
        ]

    group_ids = {
        group.id
        for group in groups
    }

    students = [
        student
        for student in get_all_students()
        if student.group_id in group_ids
    ]

    student_ids = {
        student.id
        for student in students
    }

    grades = [
        grade
        for grade in get_all_grades()
        if grade.student_id in student_ids
    ]

    achievements = [
        achievement
        for achievement in get_all_achievements()
        if achievement.student_id in student_ids
    ]

    works = get_all_practical_works()

    if grades:
        average_score = round(
            sum(grade.score for grade in grades) / len(grades),
            2,
        )
    else:
        average_score = None

    # Формируем статистику каждой группы.
    group_statistics = []

    for group in groups:
        group_students = [
            student
            for student in students
            if student.group_id == group.id
        ]

        current_student_ids = {
            student.id
            for student in group_students
        }

        group_grades = [
            grade
            for grade in grades
            if grade.student_id in current_student_ids
        ]

        group_achievements = [
            achievement
            for achievement in achievements
            if achievement.student_id in current_student_ids
        ]

        if group_grades:
            group_average = round(
                sum(grade.score for grade in group_grades)
                / len(group_grades),
                2,
            )
        else:
            group_average = None

        group_statistics.append(
            GroupStatistics(
                group=group,
                students_count=len(group_students),
                grades_count=len(group_grades),
                average_score=group_average,
                achievements_count=len(group_achievements),
            )
        )

    return OverallStatistics(
        students_count=len(students),
        groups_count=len(groups),
        works_count=len(works),
        grades_count=len(grades),
        achievements_count=len(achievements),
        average_score=average_score,
        group_statistics=group_statistics,
    )
