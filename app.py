
from database.connection import (
    DATABASE_PATH,
    get_connection,
    initialize_database,
)


def main() -> None:
    """Запускает систему учёта успеваемости."""

    print("=" * 55)
    print("СИСТЕМА УЧЁТА УСПЕВАЕМОСТИ СТУДЕНТОВ")
    print("=" * 55)

    # Создаём базу данных и необходимые таблицы.
    initialize_database()

    print("\nБаза данных успешно инициализирована!")
    print(f"Расположение: {DATABASE_PATH}")

    # Получаем список созданных таблиц.
    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = result.fetchall()

        print("\nСозданные таблицы:")

        for table in tables:
            print(f"- {table['name']}")

    finally:
        connection.close()

    print("\nИнициализация приложения завершена!")


if __name__ == "__main__":
    main()
