
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.connection import initialize_database
from models.grade import Grade
from models.group import Group
from models.practical_work import PracticalWork
from models.student import Student
from repositories.group_repository import add_group
from repositories.student_repository import add_student
from repositories.work_repository import add_practical_work
from repositories.grade_repository import get_grade_by_id
from services.grade_service import (
    calculate_average_score,
    create_grade,
    update_grade_score,
)


class GradeServiceTests(unittest.TestCase):
    """Тесты для бизнес-логики работы с оценками."""

    def setUp(self) -> None:
        """Создаёт временную базу данных перед тестом."""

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
                full_name="Иванов Иван Иванович",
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
        """Удаляет временную базу данных."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_create_valid_grade(self) -> None:
        """Проверяет создание корректной оценки."""

        grade_id = create_grade(
            Grade(
                student_id=self.student_id,
                work_id=self.work_id,
                score=95,
            )
        )

        saved_grade = get_grade_by_id(grade_id)

        self.assertIsNotNone(saved_grade)
        self.assertEqual(saved_grade.score, 95)

    def test_reject_score_below_zero(self) -> None:
        """Проверяет запрет отрицательной оценки."""

        with self.assertRaises(ValueError):
            create_grade(
                Grade(
                    student_id=self.student_id,
                    work_id=self.work_id,
                    score=-1,
                )
            )

    def test_reject_score_above_hundred(self) -> None:
        """Проверяет запрет оценки выше 100."""

        with self.assertRaises(ValueError):
            create_grade(
                Grade(
                    student_id=self.student_id,
                    work_id=self.work_id,
                    score=101,
                )
            )

    def test_reject_non_integer_score(self) -> None:
        """Проверяет запрет дробной оценки."""

        with self.assertRaises(ValueError):
            create_grade(
                Grade(
                    student_id=self.student_id,
                    work_id=self.work_id,
                    score=85.5,
                )
            )

    def test_calculate_average_score(self) -> None:
        """Проверяет расчёт среднего балла."""

        create_grade(
            Grade(
                student_id=self.student_id,
                work_id=self.work_id,
                score=80,
            )
        )

        create_grade(
            Grade(
                student_id=self.student_id,
                work_id=self.second_work_id,
                score=90,
            )
        )

        average = calculate_average_score(self.student_id)

        self.assertEqual(average, 85.0)

    def test_average_without_grades(self) -> None:
        """Проверяет отсутствие среднего балла без оценок."""

        average = calculate_average_score(self.student_id)

        self.assertIsNone(average)

    def test_update_grade_score(self) -> None:
        """Проверяет изменение оценки и пересчёт среднего."""

        grade_id = create_grade(
            Grade(
                student_id=self.student_id,
                work_id=self.work_id,
                score=70,
            )
        )

        create_grade(
            Grade(
                student_id=self.student_id,
                work_id=self.second_work_id,
                score=90,
            )
        )

        result = update_grade_score(grade_id, 100)

        average = calculate_average_score(self.student_id)

        self.assertTrue(result)
        self.assertEqual(average, 95.0)

    def test_update_nonexistent_grade(self) -> None:
        """Проверяет изменение несуществующей оценки."""

        result = update_grade_score(99999, 90)

        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
