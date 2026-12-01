
import sqlite3

from database.connection import get_connection
from models.group import Group


def _row_to_group(row: sqlite3.Row) -> Group:
    """Преобразует строку базы данных в объект Group."""

    return Group(
        id=row["id"],
        admission_year=row["admission_year"],
        group_number=row["group_number"],
        subgroup_number=row["subgroup_number"],
    )


def add_group(group: Group) -> int:
    """Добавляет учебную группу и возвращает её идентификатор."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO groups (
                admission_year,
                group_number,
                subgroup_number
            )
            VALUES (?, ?, ?)
            """,
            (
                group.admission_year,
                group.group_number,
                group.subgroup_number,
            ),
        )

        connection.commit()

        if cursor.lastrowid is None:
            raise RuntimeError("Не удалось получить ID группы.")

        return cursor.lastrowid

    finally:
        connection.close()


def get_group_by_id(group_id: int) -> Group | None:
    """Находит группу по идентификатору."""

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM groups WHERE id = ?",
            (group_id,),
        ).fetchone()

        if row is None:
            return None

        return _row_to_group(row)

    finally:
        connection.close()


def get_all_groups() -> list[Group]:
    """Возвращает список всех учебных групп."""

    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM groups ORDER BY admission_year, group_number"
        ).fetchall()

        return [_row_to_group(row) for row in rows]

    finally:
        connection.close()


def update_group(group: Group) -> bool:
    """Обновляет информацию об учебной группе."""

    if group.id is None:
        return False

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE groups
            SET admission_year = ?,
                group_number = ?,
                subgroup_number = ?
            WHERE id = ?
            """,
            (
                group.admission_year,
                group.group_number,
                group.subgroup_number,
                group.id,
            ),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


def delete_group(group_id: int) -> bool:
    """Удаляет учебную группу по идентификатору."""

    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM groups WHERE id = ?",
            (group_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
