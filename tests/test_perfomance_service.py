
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
from services.performance_service import get_performance_rows


class PerformanceServiceTests(unittest.TestCase):
    """Тесты для сервиса сводной успеваемости."""

    def setUp(self) -> None:
        """Создаёт временную базу данных и тестовые данные."""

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
            Student(
                "Иванов Иван",
                self.group_a_id,
                "Очная",
            )
        )

        self.petrov_id = add_student(
            Student(
                "Петров Пётр",
                self.group_a_id,
                "Очная",
            )
        )

        self.sidorov_id = add_student(
            Student(
                "Сидоров Алексей",
                self.group_b_id,
                "Заочная",
            )
        )

        self.kuznetsov_id = add_student(
            Student(
                "Кузнецов Андрей",
                self.group_c_id,
                "Очная",
            )
        )

        self.work_a_id = add_practical_work(
            PracticalWork("Практическая работа № 1")
        )

        self.work_b_id = add_practical_work(
            PracticalWork("Практическая работа № 2")
        )

        add_grade(
            Grade(self.ivan_id, self.work_a_id, 90)
        )
        add_grade(
            Grade(self.ivan_id, self.work_b_id, 70)
        )

        add_grade(
            Grade(self.petrov_id, self.work_a_id, 100)
        )

        add_grade(
            Grade(self.sidorov_id, self.work_a_id, 80)
        )
        add_grade(
            Grade(self.sidorov_id, self.work_b_id, 80)
        )

        add_achievement(
            Achievement(self.ivan_id, "Олимпиада")
        )
        add_achievement(
            Achievement(self.ivan_id, "Конференция")
        )
        add_achievement(
            Achievement(self.petrov_id, "Конкурс")
        )

        add_achievement(
            Achievement(self.kuznetsov_id, "Олимпиада")
        )
        add_achievement(
            Achievement(self.kuznetsov_id, "Конкурс")
        )
        add_achievement(
            Achievement(self.kuznetsov_id, "Проект")
        )

    def tearDown(self) -> None:
        """Удаляет временную базу данных."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_get_all_performance_rows(self) -> None:
        """Проверяет получение студентов всего проекта."""

        rows = get_performance_rows()

        self.assertEqual(len(rows), 4)

    def test_filter_by_admission_year(self) -> None:
        """Проверяет отбор студентов по году поступления."""

        rows = get_performance_rows(admission_year=2024)

        self.assertEqual(len(rows), 3)

        for row in rows:
            self.assertEqual(row.group.admission_year, 2024)

    def test_filter_by_group(self) -> None:
        """Проверяет отбор студентов конкретной группы."""

        rows = get_performance_rows(group_id=self.group_a_id)

        self.assertEqual(len(rows), 2)

        for row in rows:
            self.assertEqual(row.student.group_id, self.group_a_id)

    def test_student_performance_data(self) -> None:
        """Проверяет оценки, средний балл и достижения."""

        rows = get_performance_rows()

        ivan = next(
            row for row in rows
            if row.student.id == self.ivan_id
        )

        self.assertEqual(ivan.grades[self.work_a_id], 90)
        self.assertEqual(ivan.grades[self.work_b_id], 70)
        self.assertEqual(ivan.average_score, 80.0)
        self.assertEqual(ivan.achievements_count, 2)

    def test_sort_by_full_name(self) -> None:
        """Проверяет сортировку по ФИО."""

        rows = get_performance_rows(sort_by="full_name")

        names = [
            row.student.full_name
            for row in rows
        ]

        self.assertEqual(
            names,
            [
                "Иванов Иван",
                "Кузнецов Андрей",
                "Петров Пётр",
                "Сидоров Алексей",
            ],
        )

    def test_sort_by_average_score_descending(self) -> None:
        """Проверяет сортировку по среднему баллу."""

        rows = get_performance_rows(
            sort_by="average_score",
            descending=True,
        )

        self.assertEqual(
            rows[0].student.id,
            self.petrov_id,
        )

        self.assertEqual(
            rows[0].average_score,
            100.0,
        )

        self.assertIsNone(rows[-1].average_score)

    def test_sort_by_achievements(self) -> None:
        """Проверяет сортировку по количеству достижений."""

        rows = get_performance_rows(
            sort_by="achievements_count",
            descending=True,
        )

        self.assertEqual(
            rows[0].student.id,
            self.kuznetsov_id,
        )

        self.assertEqual(
            rows[0].achievements_count,
            3,
        )

    def test_reject_unknown_sort_parameter(self) -> None:
        """Проверяет обработку неизвестного параметра сортировки."""

        with self.assertRaises(ValueError):
            get_performance_rows(sort_by="unknown")

    def test_reject_nonexistent_group(self) -> None:
        """Проверяет обработку несуществующей группы."""

        with self.assertRaises(ValueError):
            get_performance_rows(group_id=99999)

    def test_calculate_course_result(self) -> None:
        """Проверяет сумму баллов студента за все работы."""

        rows = get_performance_rows()

        ivan = next(
            row for row in rows
            if row.student.id == self.ivan_id
        )

        # Иван получил 90 и 70 баллов.
        self.assertEqual(ivan.course_result, 160)

        # Средний балл при этом составляет 80.
        self.assertEqual(ivan.average_score, 80.0)

    def test_sort_by_course_result_descending(self) -> None:
        """Проверяет сортировку по сумме баллов."""

        rows = get_performance_rows(
            sort_by="course_result",
            descending=True,
        )

        results = [
            row.course_result
            for row in rows
        ]

        self.assertEqual(
            results,
            [160, 160, 100, 0],
        )


if __name__ == "__main__":
    unittest.main()
