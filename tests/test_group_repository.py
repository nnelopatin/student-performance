
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.connection import initialize_database
from models.group import Group
from repositories.group_repository import (
    add_group,
    get_all_groups,
    get_group_by_id,
)


class GroupRepositoryTests(unittest.TestCase):
    """Тесты для репозитория учебных групп."""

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

    def tearDown(self) -> None:
        """Удаляет временную базу данных после теста."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_add_and_get_group(self) -> None:
        """Проверяет добавление и получение группы."""

        group = Group(
            admission_year=2024,
            group_number="ЗКИ24-16Б",
            subgroup_number="1",
        )

        group_id = add_group(group)

        saved_group = get_group_by_id(group_id)

        self.assertIsNotNone(saved_group)
        self.assertEqual(saved_group.id, group_id)
        self.assertEqual(saved_group.group_number, "ЗКИ24-16Б")
        self.assertEqual(saved_group.admission_year, 2024)
        self.assertEqual(len(get_all_groups()), 1)


if __name__ == "__main__":
    unittest.main()
