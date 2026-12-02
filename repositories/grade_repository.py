
import sqlite3

from database.connection import get_connection
from models.grade import Grade


def _row_to_grade(row: sqlite3.Row) -> Grade:
    """Преобразует строку базы данных в объект Grade."""

    return Grade(
        id=row["id"],
        student_id=row["student_id"],
        work_id=row["work_id"],
        score=row["score"],
        submitted_at=row["submitted_at"],
    )


def add_grade(grade: Grade) -> int:
    """Добавляет оценку и возвращает её идентификатор."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO grades (
                student_id,
                work_id,
                score
            )
            VALUES (?, ?, ?)
            """,
            (
                grade.student_id,
                grade.work_id,
                grade.score,
            ),
        )

        connection.commit()

        if cursor.lastrowid is None:
            raise RuntimeError("Не удалось получить ID оценки.")

        return cursor.lastrowid

    finally:
        connection.close()


def get_grade_by_id(grade_id: int) -> Grade | None:
    """Получает оценку по идентификатору."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM grades WHERE id = ?",
            (grade_id,),
        ).fetchone()

        if row is None:
            return None

        return _row_to_grade(row)

    finally:
        connection.close()


def get_all_grades() -> list[Grade]:
    """Возвращает список всех оценок."""

    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM grades ORDER BY id"
        ).fetchall()

        return [_row_to_grade(row) for row in rows]

    finally:
        connection.close()


def get_grades_by_student(student_id: int) -> list[Grade]:
    """Получает все оценки определённого студента."""

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM grades
            WHERE student_id = ?
            ORDER BY id
            """,
            (student_id,),
        ).fetchall()

        return [_row_to_grade(row) for row in rows]

    finally:
        connection.close()


def get_grades_by_work(work_id: int) -> list[Grade]:
    """Получает все оценки за определённую работу."""

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM grades
            WHERE work_id = ?
            ORDER BY id
            """,
            (work_id,),
        ).fetchall()

        return [_row_to_grade(row) for row in rows]

    finally:
        connection.close()


def update_grade(grade: Grade) -> bool:
    """Изменяет балл существующей оценки."""

    if grade.id is None:
        return False

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE grades
            SET score = ?
            WHERE id = ?
            """,
            (grade.score, grade.id),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_grade(grade_id: int) -> bool:
    """Удаляет оценку по идентификатору."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM grades WHERE id = ?",
            (grade_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
