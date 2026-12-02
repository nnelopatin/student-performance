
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
from services.statistics_service import get_overall_statistics


class OverallStatisticsTests(unittest.TestCase):
    """Тесты общей статистики приложения."""

    def setUp(self) -> None:
        """Создаёт временную базу и тестовые данные."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"

        self.database_patcher = patch(
            "database.connection.DATABASE_PATH",
            self.database_path,
        )
        self.database_patcher.start()

        initialize_database()

        self.group_a_id = add_group(
            Group(2024, "ЗКИ24-16Б", "1")
        )

        self.group_b_id = add_group(
            Group(2024, "ЗКИ24-17Б", "1")
        )

        self.group_c_id = add_group(
            Group(2025, "ЗКИ25-16Б", "1")
        )

        self.ivan_id = add_student(
            Student("Иванов Иван", self.group_a_id, "Очная")
        )

        self.petrov_id = add_student(
            Student("Петров Пётр", self.group_b_id, "Очная")
        )

        self.sidorov_id = add_student(
            Student("Сидоров Алексей", self.group_c_id, "Заочная")
        )

        self.work_a_id = add_practical_work(
            PracticalWork("Практическая работа № 1")
        )

        self.work_b_id = add_practical_work(
            PracticalWork("Практическая работа № 2")
        )

        add_grade(
            Grade(self.ivan_id, self.work_a_id, 80)
        )

        add_grade(
            Grade(self.ivan_id, self.work_b_id, 100)
        )

        add_grade(
            Grade(self.petrov_id, self.work_a_id, 60)
        )

        add_achievement(
            Achievement(self.ivan_id, "Победитель олимпиады")
        )

        add_achievement(
            Achievement(self.sidorov_id, "Участник конференции")
        )

    def tearDown(self) -> None:
        """Удаляет временную базу."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_get_all_statistics(self) -> None:
        """Проверяет общую статистику всех годов."""

        result = get_overall_statistics()

        self.assertEqual(result.students_count, 3)
        self.assertEqual(result.groups_count, 3)
        self.assertEqual(result.works_count, 2)
        self.assertEqual(result.grades_count, 3)
        self.assertEqual(result.achievements_count, 2)
        self.assertEqual(result.average_score, 80.0)

    def test_filter_statistics_by_year(self) -> None:
        """Проверяет фильтрацию по году поступления."""

        result = get_overall_statistics(2024)

        self.assertEqual(result.students_count, 2)
        self.assertEqual(result.groups_count, 2)
        self.assertEqual(result.grades_count, 3)
        self.assertEqual(result.achievements_count, 1)
        self.assertEqual(result.average_score, 80.0)

    def test_group_statistics(self) -> None:
        """Проверяет расчёт статистики отдельных групп."""

        result = get_overall_statistics(2024)

        group_a = next(
            item
            for item in result.group_statistics
            if item.group.id == self.group_a_id
        )

        self.assertEqual(group_a.students_count, 1)
        self.assertEqual(group_a.grades_count, 2)
        self.assertEqual(group_a.average_score, 90.0)
        self.assertEqual(group_a.achievements_count, 1)

    def test_group_without_grades(self) -> None:
        """Проверяет группу без выставленных оценок."""

        result = get_overall_statistics(2025)

        group = result.group_statistics[0]

        self.assertEqual(group.students_count, 1)
        self.assertEqual(group.grades_count, 0)
        self.assertIsNone(group.average_score)

    def test_year_without_students(self) -> None:
        """Проверяет год без учебных групп."""

        result = get_overall_statistics(2030)

        self.assertEqual(result.students_count, 0)
        self.assertEqual(result.groups_count, 0)
        self.assertEqual(result.grades_count, 0)
        self.assertEqual(result.achievements_count, 0)
        self.assertIsNone(result.average_score)


if __name__ == "__main__":
    unittest.main()
