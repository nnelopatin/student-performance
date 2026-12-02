from models.group import Group
from models.student import Student
from models.practical_work import PracticalWork
from models.grade import Grade
from models.achievement import Achievement


def test_models() -> None:
    """Проверяет создание объектов моделей."""

    group = Group(
        admission_year=2024,
        group_number="ЗКИ24-16Б",
        subgroup_number="1"
    )

    student = Student(
        full_name="Иванов Иван Иванович",
        group_id=1,
        study_form="Очная"
    )

    work = PracticalWork(
        title="Практическая работа № 1",
        description="Изучение структур данных"
    )

    grade = Grade(
        student_id=1,
        work_id=1,
        score=95
    )

    achievement = Achievement(
        student_id=1,
        title="Участник олимпиады"
    )

    print("\nПроверка моделей:")
    print(group)
    print(student)
    print(work)
    print(grade)
    print(achievement)


if __name__ == "__main__":
    test_models()
