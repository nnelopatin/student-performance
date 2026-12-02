
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.connection import initialize_database
from models.achievement import Achievement
from models.grade import Grade
from models.group import Group
from models.practical_work import PracticalWork
from models.student import Student
from repositories.achievement_repository import add_achievement
from repositories.grade_repository import add_grade
from repositories.group_repository import add_group
from repositories.student_repository import add_student
from repositories.work_repository import add_practical_work
from services.statistics_service import (
    get_all_student_statistics,
    get_sorted_student_statistics,
    get_student_statistics,
)


class StatisticsServiceTests(unittest.TestCase):
    """Тесты для сервиса статистики."""

    def setUp(self) -> None:
        """Создаёт временную базу данных перед каждым тестом."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"

        self.database_patcher = patch(
            "database.connection.DATABASE_PATH",
            self.database_path,
        )
        self.database_patcher.start()

        initialize_database()

        self.group_id = add_group(
            Group(
                admission_year=2024,
                group_number="ЗКИ24-16Б",
                subgroup_number="1",
            )
        )

        self.student_id = add_student(
            Student(
                full_name="Иванов Иван",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        self.second_student_id = add_student(
            Student(
                full_name="Петров Пётр",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        self.third_student_id = add_student(
            Student(
                full_name="Сидоров Алексей",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        self.work_id = add_practical_work(
            PracticalWork(title="Практическая работа № 1")
        )

        self.second_work_id = add_practical_work(
            PracticalWork(title="Практическая работа № 2")
        )

    def tearDown(self) -> None:
        """Удаляет временную базу данных после теста."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_get_student_statistics(self) -> None:
        """Проверяет получение статистики студента."""

        add_grade(
            Grade(self.student_id, self.work_id, 80)
        )

        add_grade(
            Grade(self.student_id, self.second_work_id, 100)
        )

        add_achievement(
            Achievement(
                self.student_id,
                "Победитель олимпиады",
            )
        )

        add_achievement(
            Achievement(
                self.student_id,
                "Участник конференции",
            )
        )

        result = get_student_statistics(self.student_id)

        self.assertIsNotNone(result)
        self.assertEqual(result.average_score, 90.0)
        self.assertEqual(result.achievements_count, 2)

    def test_get_nonexistent_student_statistics(self) -> None:
        """Проверяет поиск статистики несуществующего студента."""

        result = get_student_statistics(99999)

        self.assertIsNone(result)

    def test_student_without_grades(self) -> None:
        """Проверяет студента без выставленных оценок."""

        result = get_student_statistics(
            self.third_student_id
        )

        self.assertIsNotNone(result)
        self.assertIsNone(result.average_score)
        self.assertEqual(result.achievements_count, 0)

    def test_get_all_student_statistics(self) -> None:
        """Проверяет получение статистики всех студентов."""

        statistics = get_all_student_statistics()

        self.assertEqual(len(statistics), 3)

    def test_sort_by_full_name(self) -> None:
        """Проверяет сортировку студентов по ФИО."""

        statistics = get_sorted_student_statistics(
            sort_by="full_name"
        )

        names = [
            item.student.full_name
            for item in statistics
        ]

        self.assertEqual(
            names,
            [
                "Иванов Иван",
                "Петров Пётр",
                "Сидоров Алексей",
            ],
        )

    def test_sort_by_average_score_descending(self) -> None:
        """Проверяет сортировку по среднему баллу."""

        add_grade(
            Grade(self.student_id, self.work_id, 90)
        )

        add_grade(
            Grade(self.second_student_id, self.work_id, 70)
        )

        statistics = get_sorted_student_statistics(
            sort_by="average_score",
            descending=True,
        )

        names = [
            item.student.full_name
            for item in statistics
        ]

        self.assertEqual(
            names,
            [
                "Иванов Иван",
                "Петров Пётр",
                "Сидоров Алексей",
            ],
        )

        self.assertIsNone(statistics[-1].average_score)

    def test_sort_by_achievements_count(self) -> None:
        """Проверяет сортировку по количеству достижений."""

        add_achievement(
            Achievement(
                self.student_id,
                "Победитель олимпиады",
            )
        )

        add_achievement(
            Achievement(
                self.student_id,
                "Участник конференции",
            )
        )

        add_achievement(
            Achievement(
                self.second_student_id,
                "Участник олимпиады",
            )
        )

        statistics = get_sorted_student_statistics(
            sort_by="achievements_count",
            descending=True,
        )

        self.assertEqual(
            statistics[0].student.full_name,
            "Иванов Иван",
        )

        self.assertEqual(
            statistics[0].achievements_count,
            2,
        )

    def test_reject_unknown_sort_parameter(self) -> None:
        """Проверяет обработку неизвестного параметра сортировки."""

        with self.assertRaises(ValueError):
            get_sorted_student_statistics(
                sort_by="unknown"
            )


if __name__ == "__main__":
    unittest.main()
