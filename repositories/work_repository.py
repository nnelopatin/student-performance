
import sqlite3

from database.connection import get_connection
from models.practical_work import PracticalWork


def _row_to_practical_work(
    row: sqlite3.Row,
) -> PracticalWork:
    """Преобразует строку базы данных в объект PracticalWork."""

    return PracticalWork(
        id=row["id"],
        title=row["title"],
        description=row["description"],
    )


def add_practical_work(work: PracticalWork) -> int:
    """Добавляет практическую работу."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO practical_works (title, description)
            VALUES (?, ?)
            """,
            (work.title, work.description),
        )

        connection.commit()

        if cursor.lastrowid is None:
            raise RuntimeError(
                "Не удалось получить ID практической работы."
            )

        return cursor.lastrowid

    finally:
        connection.close()


def get_practical_work_by_id(
    work_id: int,
) -> PracticalWork | None:
    """Получает практическую работу по ID."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM practical_works WHERE id = ?",
            (work_id,),
        ).fetchone()

        if row is None:
            return None

        return _row_to_practical_work(row)

    finally:
        connection.close()


def get_all_practical_works() -> list[PracticalWork]:
    """Получает список всех практических работ."""

    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM practical_works ORDER BY id"
        ).fetchall()

        return [
            _row_to_practical_work(row)
            for row in rows
        ]

    finally:
        connection.close()


def update_practical_work(work: PracticalWork) -> bool:
    """Изменяет информацию о практической работе."""

    if work.id is None:
        return False

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE practical_works
            SET title = ?,
                description = ?
            WHERE id = ?
            """,
            (work.title, work.description, work.id),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_practical_work(work_id: int) -> bool:
    """Удаляет практическую работу."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM practical_works WHERE id = ?",
            (work_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
