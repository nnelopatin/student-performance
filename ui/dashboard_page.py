
import tkinter as tk

from repositories.group_repository import get_all_groups
from repositories.student_repository import get_all_students
from repositories.work_repository import get_all_practical_works
from repositories.grade_repository import get_all_grades


class DashboardPage(tk.Frame):
    """Главная страница со статистикой приложения."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Создаёт элементы главной страницы."""

        # Заголовок страницы.
        header = tk.Frame(
            self,
            bg="#F1F5F9",
        )
        header.pack(
            fill="x",
            padx=35,
            pady=(35, 25),
        )

        title = tk.Label(
            header,
            text="Панель управления",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            header,
            text="Общая информация об успеваемости студентов.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        )
        subtitle.pack(anchor="w", pady=(8, 0))

        # Получаем статистику из базы данных.
        statistics = self._get_statistics()

        # Контейнер для карточек.
        cards_frame = tk.Frame(
            self,
            bg="#F1F5F9",
        )
        cards_frame.pack(
            fill="x",
            padx=27,
        )

        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)

        cards = [
            ("Студенты", statistics["students"], "Всего в системе"),
            ("Группы", statistics["groups"], "Учебные группы"),
            (
                "Практические работы",
                statistics["works"],
                "Создано заданий",
            ),
            (
                "Средний балл",
                statistics["average"],
                "По всем выставленным оценкам",
            ),
        ]

        for index, (name, value, description) in enumerate(cards):
            row = index // 2
            column = index % 2

            self._create_card(
                cards_frame,
                name,
                value,
                description,
                row,
                column,
            )

        # Информационная подпись.
        note = tk.Label(
            self,
            text=(
                "Показатели автоматически загружаются "
                "из базы данных SQLite."
            ),
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#64748B",
        )
        note.pack(
            anchor="w",
            padx=35,
            pady=20,
        )

    def _create_card(
        self,
        parent: tk.Widget,
        title: str,
        value: str,
        description: str,
        row: int,
        column: int,
    ) -> None:
        """Создаёт карточку статистики."""

        card = tk.Frame(
            parent,
            bg="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#E2E8F0",
            padx=22,
            pady=20,
        )

        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=8,
            pady=8,
        )

        title_label = tk.Label(
            card,
            text=title,
            font=("Arial", 12),
            bg="#FFFFFF",
            fg="#64748B",
        )
        title_label.pack(anchor="w")

        value_label = tk.Label(
            card,
            text=value,
            font=("Arial", 28, "bold"),
            bg="#FFFFFF",
            fg="#172338",
        )
        value_label.pack(anchor="w", pady=(12, 5))

        description_label = tk.Label(
            card,
            text=description,
            font=("Arial", 9),
            bg="#FFFFFF",
            fg="#94A3B8",
        )
        description_label.pack(anchor="w")

    @staticmethod
    def _get_statistics() -> dict[str, str]:
        """Получает статистические показатели из базы данных."""

        students = get_all_students()
        groups = get_all_groups()
        works = get_all_practical_works()
        grades = get_all_grades()

        if grades:
            average_score = sum(
                grade.score for grade in grades
            ) / len(grades)

            average = f"{average_score:.1f}"
        else:
            average = "—"

        return {
            "students": str(len(students)),
            "groups": str(len(groups)),
            "works": str(len(works)),
            "average": average,
        }
