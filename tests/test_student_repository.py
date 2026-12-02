
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.connection import initialize_database
from models.group import Group
from models.student import Student
from repositories.group_repository import add_group
from repositories.student_repository import (
    add_student,
    delete_student,
    get_all_students,
    get_student_by_id,
    get_students_by_group,
    update_student,
)


class StudentRepositoryTests(unittest.TestCase):
    """Тесты для репозитория студентов."""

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

    def tearDown(self) -> None:
        """Удаляет временную базу данных после теста."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_add_and_get_student(self) -> None:
        """Проверяет добавление и получение студента."""

        student = Student(
            full_name="Иванов Иван Иванович",
            group_id=self.group_id,
            study_form="Очная",
        )

        student_id = add_student(student)

        saved_student = get_student_by_id(student_id)

        self.assertIsNotNone(saved_student)
        self.assertEqual(saved_student.id, student_id)
        self.assertEqual(
            saved_student.full_name,
            "Иванов Иван Иванович",
        )

    def test_get_all_students(self) -> None:
        """Проверяет получение списка студентов."""

        add_student(
            Student(
                full_name="Иванов Иван",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        add_student(
            Student(
                full_name="Петров Пётр",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        students = get_all_students()

        self.assertEqual(len(students), 2)

    def test_get_students_by_group(self) -> None:
        """Проверяет получение студентов конкретной группы."""

        second_group_id = add_group(
            Group(
                admission_year=2025,
                group_number="ЗКИ25-16Б",
                subgroup_number="1",
            )
        )

        add_student(
            Student(
                full_name="Иванов Иван",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        add_student(
            Student(
                full_name="Петров Пётр",
                group_id=second_group_id,
                study_form="Заочная",
            )
        )

        students = get_students_by_group(self.group_id)

        self.assertEqual(len(students), 1)
        self.assertEqual(students[0].full_name, "Иванов Иван")

    def test_update_student(self) -> None:
        """Проверяет изменение информации о студенте."""

        student = Student(
            full_name="Иванов Иван",
            group_id=self.group_id,
            study_form="Очная",
        )

        student_id = add_student(student)

        updated_student = Student(
            id=student_id,
            full_name="Иванов Иван Иванович",
            group_id=self.group_id,
            study_form="Заочная",
            vk_url="https://vk.com/example",
        )

        result = update_student(updated_student)

        saved_student = get_student_by_id(student_id)

        self.assertTrue(result)
        self.assertIsNotNone(saved_student)
        self.assertEqual(
            saved_student.full_name,
            "Иванов Иван Иванович",
        )
        self.assertEqual(saved_student.study_form, "Заочная")

    def test_delete_student(self) -> None:
        """Проверяет удаление студента."""

        student_id = add_student(
            Student(
                full_name="Иванов Иван",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        result = delete_student(student_id)

        self.assertTrue(result)
        self.assertIsNone(get_student_by_id(student_id))

    def test_student_cannot_have_nonexistent_group(self) -> None:
        """Проверяет защиту внешнего ключа."""

        student = Student(
            full_name="Невозможный Студент",
            group_id=99999,
            study_form="Очная",
        )

        with self.assertRaises(sqlite3.IntegrityError):
            add_student(student)


if __name__ == "__main__":
    unittest.main()
