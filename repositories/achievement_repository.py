
import sqlite3

from database.connection import get_connection
from models.achievement import Achievement


def _row_to_achievement(row: sqlite3.Row) -> Achievement:
    """Преобразует строку базы данных в объект Achievement."""

    return Achievement(
        id=row["id"],
        student_id=row["student_id"],
        title=row["title"],
        description=row["description"],
        created_at=row["created_at"],
    )


def add_achievement(achievement: Achievement) -> int:
    """Добавляет достижение и возвращает его идентификатор."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO achievements (
                student_id,
                title,
                description
            )
            VALUES (?, ?, ?)
            """,
            (
                achievement.student_id,
                achievement.title,
                achievement.description,
            ),
        )

        connection.commit()

        if cursor.lastrowid is None:
            raise RuntimeError(
                "Не удалось получить ID достижения."
            )

        return cursor.lastrowid

    finally:
        connection.close()


def get_achievement_by_id(
    achievement_id: int,
) -> Achievement | None:
    """Получает достижение по идентификатору."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM achievements WHERE id = ?",
            (achievement_id,),
        ).fetchone()

        if row is None:
            return None

        return _row_to_achievement(row)

    finally:
        connection.close()


def get_all_achievements() -> list[Achievement]:
    """Возвращает список всех достижений."""

    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM achievements ORDER BY id"
        ).fetchall()

        return [
            _row_to_achievement(row)
            for row in rows
        ]

    finally:
        connection.close()


def get_achievements_by_student(
    student_id: int,
) -> list[Achievement]:
    """Получает все достижения конкретного студента."""

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM achievements
            WHERE student_id = ?
            ORDER BY id
            """,
            (student_id,),
        ).fetchall()

        return [
            _row_to_achievement(row)
            for row in rows
        ]

    finally:
        connection.close()


def update_achievement(achievement: Achievement) -> bool:
    """Изменяет информацию о достижении."""

    if achievement.id is None:
        return False

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE achievements
            SET title = ?,
                description = ?
            WHERE id = ?
            """,
            (
                achievement.title,
                achievement.description,
                achievement.id,
            ),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_achievement(achievement_id: int) -> bool:
    """Удаляет достижение по идентификатору."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM achievements WHERE id = ?",
            (achievement_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
