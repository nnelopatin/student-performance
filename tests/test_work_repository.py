
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.connection import initialize_database
from models.practical_work import PracticalWork
from repositories.work_repository import (
    add_practical_work,
    delete_practical_work,
    get_all_practical_works,
    get_practical_work_by_id,
    update_practical_work,
)


class PracticalWorkRepositoryTests(unittest.TestCase):
    """Тесты репозитория практических работ."""

    def setUp(self) -> None:
        """Подготавливает временную базу данных."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"

        self.database_patcher = patch(
            "database.connection.DATABASE_PATH",
            self.database_path,
        )
        self.database_patcher.start()

        initialize_database()

    def tearDown(self) -> None:
        """Удаляет временную базу данных."""

        self.database_patcher.stop()
        self.temp_dir.cleanup()

    def test_add_and_get_work(self) -> None:
        """Проверяет добавление и получение работы."""

        work = PracticalWork(
            title="Практическая работа № 1",
            description="Изучение Python",
        )

        work_id = add_practical_work(work)

        saved_work = get_practical_work_by_id(work_id)

        self.assertIsNotNone(saved_work)
        self.assertEqual(saved_work.id, work_id)
        self.assertEqual(
            saved_work.title,
            "Практическая работа № 1",
        )

    def test_get_all_works(self) -> None:
        """Проверяет получение списка работ."""

        add_practical_work(
            PracticalWork(title="Практическая работа № 1")
        )

        add_practical_work(
            PracticalWork(title="Практическая работа № 2")
        )

        works = get_all_practical_works()

        self.assertEqual(len(works), 2)

    def test_update_work(self) -> None:
        """Проверяет изменение практической работы."""

        work_id = add_practical_work(
            PracticalWork(title="Старая работа")
        )

        updated_work = PracticalWork(
            id=work_id,
            title="Новая работа",
            description="Новое описание",
        )

        result = update_practical_work(updated_work)

        saved_work = get_practical_work_by_id(work_id)

        self.assertTrue(result)
        self.assertIsNotNone(saved_work)
        self.assertEqual(saved_work.title, "Новая работа")
        self.assertEqual(
            saved_work.description,
            "Новое описание",
        )

    def test_delete_work(self) -> None:
        """Проверяет удаление практической работы."""

        work_id = add_practical_work(
            PracticalWork(title="Работа для удаления")
        )

        result = delete_practical_work(work_id)

        self.assertTrue(result)
        self.assertIsNone(
            get_practical_work_by_id(work_id)
        )

    def test_get_nonexistent_work(self) -> None:
        """Проверяет поиск несуществующей работы."""

        result = get_practical_work_by_id(99999)

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
