
import tkinter as tk
from tkinter import ttk

from repositories.group_repository import get_all_groups
from services.statistics_service import get_overall_statistics


class StatisticsPage(tk.Frame):
    """Страница общей статистики успеваемости."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self.year_var = tk.StringVar(value="Все годы")

        self._create_widgets()
        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт интерфейс статистики."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        tk.Label(
            header,
            text="Статистика успеваемости",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Анализ результатов студентов и учебных групп.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        ).pack(anchor="w", pady=(8, 0))

        # Выбор года.
        filters = tk.Frame(self, bg="#F1F5F9")
        filters.pack(fill="x", padx=35, pady=(0, 15))

        tk.Label(
            filters,
            text="Год поступления:",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(side="left", padx=(0, 10))

        self.year_combo = ttk.Combobox(
            filters,
            textvariable=self.year_var,
            state="readonly",
            width=18,
        )
        self.year_combo.pack(side="left")

        self.year_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh(),
        )

        tk.Button(
            filters,
            text="Обновить",
            command=self.refresh,
            font=("Arial", 10),
            bg="#64748B",
            fg="#FFFFFF",
            activebackground="#64748B",
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            cursor="hand2",
        ).pack(side="left", padx=10)

        # Карточки статистики.
        self.cards_frame = tk.Frame(
            self,
            bg="#F1F5F9",
        )
        self.cards_frame.pack(
            fill="x",
            padx=27,
        )

        for column in range(3):
            self.cards_frame.grid_columnconfigure(
                column,
                weight=1,
            )

        self.card_values = {}

        metrics = [
            ("students", "Студенты", 0, 0),
            ("groups", "Учебные группы", 0, 1),
            ("works", "Практические работы", 0, 2),
            ("grades", "Выставленные оценки", 1, 0),
            ("achievements", "Достижения", 1, 1),
            ("average", "Средний балл", 1, 2),
        ]

        for key, title, row, column in metrics:
            self._create_card(
                key,
                title,
                row,
                column,
            )

        # Таблица статистики групп.
        table_title = tk.Label(
            self,
            text="Сравнение учебных групп",
            font=("Arial", 16, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        table_title.pack(
            anchor="w",
            padx=35,
            pady=(25, 12),
        )

        table_frame = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#E2E8F0",
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=(0, 10),
        )

        columns = (
            "group",
            "subgroup",
            "students",
            "grades",
            "average",
            "achievements",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8,
        )

        headings = {
            "group": "Группа",
            "subgroup": "Подгруппа",
            "students": "Студенты",
            "grades": "Оценки",
            "average": "Средний балл",
            "achievements": "Достижения",
        }

        widths = {
            "group": 180,
            "subgroup": 100,
            "students": 90,
            "grades": 90,
            "average": 130,
            "achievements": 110,
        }

        for column in columns:
            self.tree.heading(
                column,
                text=headings[column],
            )

            self.tree.column(
                column,
                width=widths[column],
                minwidth=70,
                stretch=True,
                anchor="center",
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set,
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=10,
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=10,
        )

        self.status_label = tk.Label(
            self,
            text="",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#64748B",
        )
        self.status_label.pack(
            anchor="w",
            padx=35,
            pady=(5, 10),
        )

    def _create_card(
        self,
        key: str,
        title: str,
        row: int,
        column: int,
    ) -> None:
        """Создаёт карточку статистики."""

        card = tk.Frame(
            self.cards_frame,
            bg="#FFFFFF",
            highlightthickness=1,
            highlightbackground="#E2E8F0",
            padx=18,
            pady=15,
        )

        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=8,
            pady=8,
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 10),
            bg="#FFFFFF",
            fg="#64748B",
        ).pack(anchor="w")

        value_label = tk.Label(
            card,
            text="—",
            font=("Arial", 25, "bold"),
            bg="#FFFFFF",
            fg="#172338",
        )
        value_label.pack(anchor="w", pady=(8, 0))

        self.card_values[key] = value_label

    def refresh(self) -> None:
        """Обновляет показатели и таблицу групп."""

        groups = get_all_groups()

        years = sorted(
            {
                group.admission_year
                for group in groups
            },
            reverse=True,
        )

        year_options = ["Все годы"] + [
            str(year)
            for year in years
        ]

        self.year_combo.configure(values=year_options)

        if self.year_var.get() not in year_options:
            self.year_var.set("Все годы")

        selected_year = self.year_var.get()

        admission_year = (
            int(selected_year)
            if selected_year != "Все годы"
            else None
        )

        statistics = get_overall_statistics(admission_year)

        values = {
            "students": statistics.students_count,
            "groups": statistics.groups_count,
            "works": statistics.works_count,
            "grades": statistics.grades_count,
            "achievements": statistics.achievements_count,
            "average": (
                f"{statistics.average_score:.2f}"
                if statistics.average_score is not None
                else "—"
            ),
        }

        for key, value in values.items():
            self.card_values[key].configure(
                text=str(value)
            )

        # Обновляем таблицу групп.
        for item in self.tree.get_children():
            self.tree.delete(item)

        for item in statistics.group_statistics:
            self.tree.insert(
                "",
                "end",
                iid=str(item.group.id),
                values=(
                    item.group.group_number,
                    item.group.subgroup_number,
                    item.students_count,
                    item.grades_count,
                    (
                        f"{item.average_score:.2f}"
                        if item.average_score is not None
                        else "—"
                    ),
                    item.achievements_count,
                ),
            )

        self.status_label.configure(
            text=(
                f"Показана статистика: {selected_year}. "
                f"Количество учебных групп: "
                f"{statistics.groups_count}."
            )
        )
