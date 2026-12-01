
import sqlite3
from pathlib import Path


# Путь к папке с текущим файлом.
DATABASE_DIR = Path(__file__).resolve().parent

# Путь к файлу базы данных.
DATABASE_PATH = DATABASE_DIR / "student_performance.db"

# Путь к SQL-файлу со структурой базы данных.
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection() -> sqlite3.Connection:
    """Создаёт и возвращает подключение к базе данных."""

    connection = sqlite3.connect(DATABASE_PATH)

    # Возвращаем строки базы данных в виде словареподобных объектов.
    connection.row_factory = sqlite3.Row

    # Включаем проверку внешних ключей.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database() -> None:
    """Создаёт таблицы базы данных при необходимости."""

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    connection = get_connection()

    try:
        connection.executescript(schema)
        connection.commit()
    finally:
        connection.close()
