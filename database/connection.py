
import sqlite3
import sys
from pathlib import Path


# Определяем расположение базы данных.
# При запуске через Python она находится в папке database.
# При запуске EXE — рядом с исполняемым файлом.
if getattr(sys, "frozen", False):
    DATABASE_DIR = Path(sys.executable).resolve().parent
else:
    DATABASE_DIR = Path(__file__).resolve().parent

# Создаём папку, если она отсутствует.
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# Путь к файлу базы данных.
DATABASE_PATH = DATABASE_DIR / "student_performance.db"

# Путь к SQL-файлу со структурой базы данных.
# Он будет включён в сборку PyInstaller.
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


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
