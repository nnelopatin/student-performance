
import sqlite3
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
from repositories.grade_repository import (
    add_grade,
    delete_grade,
    get_all_grades,
    get_grade_by_id,
    get_grades_by_student,
    get_grades_by_work,
    update_grade,
)


class GradeRepositoryTests(unittest.TestCase):
    """Тесты для репозитория оценок."""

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
                full_name="Иванов Иван Иванович",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        self.work_id = add_practical_work(
            PracticalWork(
                title="Практическая работа № 1",
                description="Изучение Python",
            )
        )

    def tearDown(self) -> None:
        """Удаляет временную базу данных после теста."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def _add_second_student(self) -> int:
        """Создаёт второго тестового студента."""

        return add_student(
            Student(
                full_name="Петров Пётр Петрович",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

    def _add_second_work(self) -> int:
        """Создаёт вторую тестовую практическую работу."""

        return add_practical_work(
            PracticalWork(
                title="Практическая работа № 2",
                description="Работа с базами данных",
            )
        )

    def test_add_and_get_grade(self) -> None:
        """Проверяет добавление и получение оценки."""

        grade_id = add_grade(
            Grade(
                student_id=self.student_id,
                work_id=self.work_id,
                score=95,
            )
        )

        saved_grade = get_grade_by_id(grade_id)

        self.assertIsNotNone(saved_grade)
        self.assertEqual(saved_grade.id, grade_id)
        self.assertEqual(saved_grade.score, 95)
        self.assertEqual(saved_grade.student_id, self.student_id)
        self.assertEqual(saved_grade.work_id, self.work_id)
        self.assertIsNotNone(saved_grade.submitted_at)

    def test_get_all_grades(self) -> None:
        """Проверяет получение списка всех оценок."""

        second_work_id = self._add_second_work()

        add_grade(
            Grade(self.student_id, self.work_id, 90)
        )
        add_grade(
            Grade(self.student_id, second_work_id, 85)
        )

        grades = get_all_grades()

        self.assertEqual(len(grades), 2)

    def test_get_grades_by_student(self) -> None:
        """Проверяет получение оценок конкретного студента."""

        second_work_id = self._add_second_work()
        second_student_id = self._add_second_student()

        add_grade(
            Grade(self.student_id, self.work_id, 90)
        )
        add_grade(
            Grade(self.student_id, second_work_id, 85)
        )
        add_grade(
            Grade(second_student_id, self.work_id, 70)
        )

        grades = get_grades_by_student(self.student_id)

        self.assertEqual(len(grades), 2)

        for grade in grades:
            self.assertEqual(grade.student_id, self.student_id)

    def test_get_grades_by_work(self) -> None:
        """Проверяет получение оценок за конкретную работу."""

        second_student_id = self._add_second_student()
        second_work_id = self._add_second_work()

        add_grade(
            Grade(self.student_id, self.work_id, 90)
        )
        add_grade(
            Grade(second_student_id, self.work_id, 75)
        )
        add_grade(
            Grade(self.student_id, second_work_id, 85)
        )

        grades = get_grades_by_work(self.work_id)

        self.assertEqual(len(grades), 2)

        for grade in grades:
            self.assertEqual(grade.work_id, self.work_id)

    def test_update_grade(self) -> None:
        """Проверяет изменение оценки."""

        grade_id = add_grade(
            Grade(self.student_id, self.work_id, 70)
        )

        updated_grade = Grade(
            id=grade_id,
            student_id=self.student_id,
            work_id=self.work_id,
            score=95,
        )

        result = update_grade(updated_grade)

        saved_grade = get_grade_by_id(grade_id)

        self.assertTrue(result)
        self.assertIsNotNone(saved_grade)
        self.assertEqual(saved_grade.score, 95)

    def test_delete_grade(self) -> None:
        """Проверяет удаление оценки."""

        grade_id = add_grade(
            Grade(self.student_id, self.work_id, 90)
        )

        result = delete_grade(grade_id)

        self.assertTrue(result)
        self.assertIsNone(get_grade_by_id(grade_id))

    def test_get_nonexistent_grade(self) -> None:
        """Проверяет поиск несуществующей оценки."""

        result = get_grade_by_id(99999)

        self.assertIsNone(result)

    def test_duplicate_grade_is_not_allowed(self) -> None:
        """Проверяет запрет повторной оценки одной работы."""

        add_grade(
            Grade(self.student_id, self.work_id, 90)
        )

        with self.assertRaises(sqlite3.IntegrityError):
            add_grade(
                Grade(self.student_id, self.work_id, 85)
            )

    def test_invalid_score_is_not_allowed(self) -> None:
        """Проверяет ограничение оценки от 0 до 100."""

        with self.assertRaises(sqlite3.IntegrityError):
            add_grade(
                Grade(self.student_id, self.work_id, 101)
            )

    def test_grade_cannot_reference_nonexistent_student(
        self,
    ) -> None:
        """Проверяет защиту внешнего ключа студента."""

        with self.assertRaises(sqlite3.IntegrityError):
            add_grade(
                Grade(
                    student_id=99999,
                    work_id=self.work_id,
                    score=90,
                )
            )


if __name__ == "__main__":
    unittest.main()
