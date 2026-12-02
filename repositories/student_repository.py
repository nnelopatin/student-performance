
import sqlite3

from database.connection import get_connection
from models.student import Student


def _row_to_student(row: sqlite3.Row) -> Student:
    """Преобразует строку базы данных в объект Student."""

    return Student(
        id=row["id"],
        full_name=row["full_name"],
        group_id=row["group_id"],
        study_form=row["study_form"],
        vk_url=row["vk_url"],
        git_url=row["git_url"],
    )


def add_student(student: Student) -> int:
    """Добавляет студента и возвращает его идентификатор."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO students (
                full_name,
                group_id,
                study_form,
                vk_url,
                git_url
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                student.full_name,
                student.group_id,
                student.study_form,
                student.vk_url,
                student.git_url,
            ),
        )

        connection.commit()

        if cursor.lastrowid is None:
            raise RuntimeError("Не удалось получить ID студента.")

        return cursor.lastrowid

    finally:
        connection.close()


def get_student_by_id(student_id: int) -> Student | None:
    """Находит студента по идентификатору."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()

        if row is None:
            return None

        return _row_to_student(row)

    finally:
        connection.close()


def get_all_students() -> list[Student]:
    """Возвращает список всех студентов."""

    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM students ORDER BY id"
        ).fetchall()

        return [_row_to_student(row) for row in rows]

    finally:
        connection.close()


def get_students_by_group(group_id: int) -> list[Student]:
    """Возвращает студентов определённой группы."""

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM students
            WHERE group_id = ?
            ORDER BY id
            """,
            (group_id,),
        ).fetchall()

        return [_row_to_student(row) for row in rows]

    finally:
        connection.close()


def update_student(student: Student) -> bool:
    """Обновляет информацию о студенте."""

    if student.id is None:
        return False

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE students
            SET full_name = ?,
                group_id = ?,
                study_form = ?,
                vk_url = ?,
                git_url = ?
            WHERE id = ?
            """,
            (
                student.full_name,
                student.group_id,
                student.study_form,
                student.vk_url,
                student.git_url,
                student.id,
            ),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_student(student_id: int) -> bool:
    """Удаляет студента по идентификатору."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
