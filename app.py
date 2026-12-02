
from database.connection import initialize_database
from ui.main_window import MainWindow


def main() -> None:
    """Запускает приложение."""

    # Подготавливаем базу данных.
    initialize_database()

    # Создаём главное окно.
    app = MainWindow()

    # Запускаем графический интерфейс.
    app.mainloop()


if __name__ == "__main__":
    main()
