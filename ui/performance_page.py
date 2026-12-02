
import tkinter as tk
from tkinter import ttk

from repositories.group_repository import get_all_groups
from repositories.work_repository import get_all_practical_works
from services.performance_service import get_performance_rows


class PerformancePage(tk.Frame):
    """Страница сводной успеваемости студентов."""

    SORT_OPTIONS = {
        "По ФИО": "full_name",
        "По среднему баллу": "average_score",
        "По количеству достижений": "achievements_count",
        "По результату курса": "course_result",
    }

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self.scope_var = tk.StringVar(value="Весь поток")
        self.year_var = tk.StringVar()
        self.group_var = tk.StringVar()
        self.sort_var = tk.StringVar(value="По ФИО")
        self.descending_var = tk.BooleanVar(value=False)
        self.search_var = tk.StringVar()

        self.group_options: dict[str, int] = {}

        self._create_widgets()

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh(),
        )

        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт элементы страницы успеваемости."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        tk.Label(
            header,
            text="Успеваемость студентов",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w")

        tk.Label(
            header,
            text=(
                "Общая таблица потока и результаты "
                "отдельных учебных групп."
            ),
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        ).pack(anchor="w", pady=(8, 0))

        # Первая панель: выбор области просмотра.
        filters = tk.LabelFrame(
            self,
            text="Фильтры",
            font=("Arial", 10, "bold"),
            bg="#F1F5F9",
            fg="#334155",
            padx=12,
            pady=12,
        )
        filters.pack(fill="x", padx=35, pady=(0, 12))

        tk.Label(
            filters,
            text="Режим:",
            bg="#F1F5F9",
            fg="#334155",
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.scope_combo = ttk.Combobox(
            filters,
            textvariable=self.scope_var,
            values=("Весь поток", "Отдельная группа"),
            state="readonly",
            width=20,
        )
        self.scope_combo.grid(
            row=0,
            column=1,
            padx=5,
            pady=5,
        )

        tk.Label(
            filters,
            text="Год поступления:",
            bg="#F1F5F9",
            fg="#334155",
        ).grid(row=0, column=2, padx=5, pady=5, sticky="w")

        self.year_combo = ttk.Combobox(
            filters,
            textvariable=self.year_var,
            state="readonly",
            width=15,
        )
        self.year_combo.grid(
            row=0,
            column=3,
            padx=5,
            pady=5,
        )

        tk.Label(
            filters,
            text="Группа:",
            bg="#F1F5F9",
            fg="#334155",
        ).grid(row=0, column=4, padx=5, pady=5, sticky="w")

        self.group_combo = ttk.Combobox(
            filters,
            textvariable=self.group_var,
            state="disabled",
            width=23,
        )
        self.group_combo.grid(
            row=0,
            column=5,
            padx=5,
            pady=5,
        )

        filters.columnconfigure(6, weight=1)

        # Вторая панель: сортировка и поиск.
        controls = tk.Frame(self, bg="#F1F5F9")
        controls.pack(fill="x", padx=35, pady=(0, 15))

        tk.Label(
            controls,
            text="Сортировка:",
            bg="#F1F5F9",
            fg="#334155",
        ).pack(side="left", padx=(0, 8))

        self.sort_combo = ttk.Combobox(
            controls,
            textvariable=self.sort_var,
            values=list(self.SORT_OPTIONS.keys()),
            state="readonly",
            width=23,
        )
        self.sort_combo.pack(side="left", padx=(0, 10))

        ttk.Checkbutton(
            controls,
            text="По убыванию",
            variable=self.descending_var,
            command=self.refresh,
        ).pack(side="left", padx=(0, 15))

        tk.Label(
            controls,
            text="Поиск:",
            bg="#F1F5F9",
            fg="#334155",
        ).pack(side="left", padx=(0, 6))

        ttk.Entry(
            controls,
            textvariable=self.search_var,
            width=22,
        ).pack(side="left", ipady=4)

        # Кнопка обновления.
        tk.Button(
            controls,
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

        # Таблица.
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

        self.tree = ttk.Treeview(
            table_frame,
            columns=("id", "full_name", "group"),
            show="headings",
            height=14,
        )

        self.vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )

        self.horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview,
        )

        self.tree.configure(
            yscrollcommand=self.vertical_scrollbar.set,
            xscrollcommand=self.horizontal_scrollbar.set,
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=(10, 0),
        )

        self.vertical_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=(10, 0),
        )

        self.horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(10, 0),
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

        # Обработчики изменения фильтров.
        self.scope_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh(),
        )

        self.year_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh(),
        )

        self.group_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh(),
        )

        self.sort_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh(),
        )

    @staticmethod
    def _format_group(group) -> str:
        """Формирует название группы."""

        return (
            f"{group.admission_year} — "
            f"{group.group_number} — "
            f"подгруппа {group.subgroup_number}"
        )

    def _load_filters(self) -> None:
        """Обновляет списки годов и учебных групп."""

        old_year = self.year_var.get()
        old_group = self.group_var.get()

        groups = get_all_groups()

        years = sorted(
            {group.admission_year for group in groups},
            reverse=True,
        )

        group_options = {
            self._format_group(group): group.id
            for group in groups
            if group.id is not None
        }

        self.group_options = group_options

        self.year_combo.configure(
            values=[str(year) for year in years]
        )

        self.group_combo.configure(
            values=list(group_options.keys())
        )

        # Сохраняем предыдущий выбор, если он ещё существует.
        if old_year in [str(year) for year in years]:
            self.year_var.set(old_year)
        elif years:
            self.year_var.set(str(years[0]))
        else:
            self.year_var.set("")

        if old_group in group_options:
            self.group_var.set(old_group)
        elif group_options:
            self.group_var.set(next(iter(group_options)))
        else:
            self.group_var.set("")

        if self.scope_var.get() == "Весь поток":
            self.year_combo.configure(state="readonly")
            self.group_combo.configure(state="disabled")
        else:
            self.year_combo.configure(state="disabled")
            self.group_combo.configure(
                state="readonly" if group_options else "disabled"
            )

    def _configure_table(self, works) -> None:
        """Настраивает динамические столбцы таблицы."""

        columns = (
                ["id", "full_name", "group"]
                + [f"work_{work.id}" for work in works]
                + [
                    "course_result",
                    "average_score",
                    "achievements_count",
                ]
        )

        self.tree.configure(columns=columns)

        headings = {
            "id": "ID",
            "full_name": "ФИО студента",
            "group": "Группа",
            "average_score": "Средний балл",
            "achievements_count": "Достижения",
            "course_result": "Сумма баллов",
        }

        widths = {
            "id": 55,
            "full_name": 190,
            "group": 220,
            "average_score": 115,
            "achievements_count": 110,
            "course_result": 110,
        }

        self.tree.heading("id", text=headings["id"])
        self.tree.heading("full_name", text=headings["full_name"])
        self.tree.heading("group", text=headings["group"])

        self.tree.heading(
            "course_result",
            text=headings["course_result"],
        )

        for work in works:
            column = f"work_{work.id}"

            self.tree.heading(
                column,
                text=work.title,
            )

            self.tree.column(
                column,
                width=115,
                minwidth=90,
                stretch=True,
                anchor="center",
            )

        self.tree.heading(
            "average_score",
            text=headings["average_score"],
        )

        self.tree.heading(
            "achievements_count",
            text=headings["achievements_count"],
        )

        for column in columns:
            if column in widths:
                self.tree.column(
                    column,
                    width=widths[column],
                    minwidth=70,
                    stretch=True,
                    anchor="center" if column != "full_name" else "w",
                )

    def refresh(self) -> None:
        """Обновляет сводную таблицу успеваемости."""

        self._load_filters()

        for item in self.tree.get_children():
            self.tree.delete(item)

        works = get_all_practical_works()

        self._configure_table(works)

        admission_year = None
        group_id = None

        if self.scope_var.get() == "Весь поток":
            if not self.year_var.get():
                self.status_label.configure(
                    text="Сначала создайте учебные группы."
                )
                return

            admission_year = int(self.year_var.get())

        else:
            if self.group_var.get() not in self.group_options:
                self.status_label.configure(
                    text="Сначала создайте учебную группу."
                )
                return

            group_id = self.group_options[self.group_var.get()]

        sort_by = self.SORT_OPTIONS[self.sort_var.get()]

        rows = get_performance_rows(
            admission_year=admission_year,
            group_id=group_id,
            sort_by=sort_by,
            descending=self.descending_var.get(),
        )

        query = self.search_var.get().strip().casefold()

        visible_count = 0

        for row in rows:
            group_name = (
                f"{row.group.admission_year} — "
                f"{row.group.group_number} — "
                f"подгруппа {row.group.subgroup_number}"
            )

            searchable_text = (
                f"{row.student.full_name} {group_name}"
            ).casefold()

            if query not in searchable_text:
                continue

            values = [
                row.student.id,
                row.student.full_name,
                group_name,
            ]

            # Оценки по каждой практической работе.
            for work in works:
                score = row.grades.get(work.id)

                values.append(
                    score if score is not None else "—"
                )

            # Общая сумма баллов за курс.
            values.append(row.course_result)

            # Средний балл.
            values.append(
                f"{row.average_score:.2f}"
                if row.average_score is not None
                else "—"
            )

            # Количество достижений.
            values.append(row.achievements_count)

            self.tree.insert(
                "",
                "end",
                iid=str(row.student.id),
                values=values,
            )

            visible_count += 1

        if self.scope_var.get() == "Весь поток":
            scope_description = (
                f"Поток {admission_year} года поступления"
            )
        else:
            scope_description = self.group_var.get()

        self.status_label.configure(
            text=(
                f"{scope_description}. "
                f"Найдено студентов: {visible_count} "
                f"из {len(rows)}."
            )
        )
