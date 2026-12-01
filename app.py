
import sqlite3
import sys


def main() -> None:
    """Проверяет рабочее окружение проекта."""

    print("=" * 50)
    print("СИСТЕМА УЧЁТА УСПЕВАЕМОСТИ СТУДЕНТОВ")
    print("=" * 50)

    print(f"Версия Python: {sys.version.split()[0]}")
    print(f"Интерпретатор: {sys.executable}")
    print(f"Версия SQLite: {sqlite3.sqlite_version}")

    with sqlite3.connect(":memory:") as connection:
        connection.execute("""
            CREATE TABLE students (
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL
            )
        """)

        connection.execute(
            "INSERT INTO students (full_name) VALUES (?)",
            ("Иванов Иван Иванович",)
        )

        student = connection.execute(
            "SELECT * FROM students"
        ).fetchone()

        print(f"Тестовая запись: {student}")

    print("=" * 50)
    print("Проверка завершена успешно!")


if __name__ == "__main__":
    main()
