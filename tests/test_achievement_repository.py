
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.connection import initialize_database
from models.achievement import Achievement
from models.group import Group
from models.student import Student
from repositories.group_repository import add_group
from repositories.student_repository import add_student
from repositories.achievement_repository import (
    add_achievement,
    delete_achievement,
    get_all_achievements,
    get_achievement_by_id,
    get_achievements_by_student,
    update_achievement,
)


class AchievementRepositoryTests(unittest.TestCase):
    """Тесты для репозитория достижений."""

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

    def tearDown(self) -> None:
        """Удаляет временную базу данных после теста."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_add_and_get_achievement(self) -> None:
        """Проверяет добавление и получение достижения."""

        achievement_id = add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Победитель олимпиады",
                description="Первое место по программированию",
            )
        )

        saved_achievement = get_achievement_by_id(
            achievement_id
        )

        self.assertIsNotNone(saved_achievement)
        self.assertEqual(saved_achievement.id, achievement_id)
        self.assertEqual(
            saved_achievement.title,
            "Победитель олимпиады",
        )
        self.assertEqual(
            saved_achievement.student_id,
            self.student_id,
        )
        self.assertIsNotNone(saved_achievement.created_at)

    def test_get_all_achievements(self) -> None:
        """Проверяет получение списка всех достижений."""

        add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Победитель олимпиады",
            )
        )

        add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Участник конференции",
            )
        )

        achievements = get_all_achievements()

        self.assertEqual(len(achievements), 2)

    def test_get_achievements_by_student(self) -> None:
        """Проверяет получение достижений конкретного студента."""

        second_student_id = add_student(
            Student(
                full_name="Петров Пётр Петрович",
                group_id=self.group_id,
                study_form="Очная",
            )
        )

        add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Победитель олимпиады",
            )
        )

        add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Участник конференции",
            )
        )

        add_achievement(
            Achievement(
                student_id=second_student_id,
                title="Участник конкурса",
            )
        )

        achievements = get_achievements_by_student(
            self.student_id
        )

        self.assertEqual(len(achievements), 2)

        for achievement in achievements:
            self.assertEqual(
                achievement.student_id,
                self.student_id,
            )

    def test_update_achievement(self) -> None:
        """Проверяет изменение достижения."""

        achievement_id = add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Старое название",
            )
        )

        updated_achievement = Achievement(
            id=achievement_id,
            student_id=self.student_id,
            title="Новое название",
            description="Обновлённое описание",
        )

        result = update_achievement(updated_achievement)

        saved_achievement = get_achievement_by_id(
            achievement_id
        )

        self.assertTrue(result)
        self.assertIsNotNone(saved_achievement)
        self.assertEqual(
            saved_achievement.title,
            "Новое название",
        )
        self.assertEqual(
            saved_achievement.description,
            "Обновлённое описание",
        )

    def test_delete_achievement(self) -> None:
        """Проверяет удаление достижения."""

        achievement_id = add_achievement(
            Achievement(
                student_id=self.student_id,
                title="Достижение для удаления",
            )
        )

        result = delete_achievement(achievement_id)

        self.assertTrue(result)
        self.assertIsNone(
            get_achievement_by_id(achievement_id)
        )

    def test_get_nonexistent_achievement(self) -> None:
        """Проверяет поиск несуществующего достижения."""

        result = get_achievement_by_id(99999)

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
