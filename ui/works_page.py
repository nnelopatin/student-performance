
import tkinter as tk
from tkinter import messagebox, ttk

from models.practical_work import PracticalWork
from repositories.work_repository import (
    add_practical_work,
    delete_practical_work,
    get_all_practical_works,
    get_practical_work_by_id,
    update_practical_work,
)


class WorksPage(tk.Frame):
    """Страница управления практическими работами."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self.search_var = tk.StringVar()

        self._create_widgets()

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh(),
        )

        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт элементы страницы."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        tk.Label(
            header,
            text="Практические работы",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Добавление, редактирование и удаление заданий.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        ).pack(anchor="w", pady=(8, 0))

        # Поиск.
        search_frame = tk.Frame(self, bg="#F1F5F9")
        search_frame.pack(fill="x", padx=35, pady=(0, 15))

        tk.Label(
            search_frame,
            text="Поиск по названию:",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(side="left", padx=(0, 10))

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Arial", 11),
            width=35,
        )
        search_entry.pack(side="left", ipady=5)

        # Панель кнопок.
        toolbar = tk.Frame(self, bg="#F1F5F9")
        toolbar.pack(fill="x", padx=35, pady=(0, 15))

        buttons = [
            ("Добавить работу", self.add_work_dialog, "#2563EB"),
            ("Редактировать", self.edit_work_dialog, "#475569"),
            ("Удалить", self.delete_selected_work, "#DC2626"),
            ("Обновить", self.refresh, "#64748B"),
        ]

        for text, command, color in buttons:
            self._create_button(
                toolbar,
                text,
                command,
                color,
            ).pack(side="left", padx=(0, 8))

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

        columns = ("id", "title", "description")

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=14,
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Название работы")
        self.tree.heading("description", text="Описание")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("title", width=260, minwidth=150)
        self.tree.column("description", width=450, minwidth=200)

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview,
        )

        self.tree.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set,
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

        vertical_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=(10, 0),
        )

        horizontal_scrollbar.grid(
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

    @staticmethod
    def _create_button(
        parent: tk.Widget,
        text: str,
        command,
        color: str,
    ) -> tk.Button:
        """Создаёт кнопку в едином стиле."""

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 10),
            bg=color,
            fg="#FFFFFF",
            activebackground=color,
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=14,
            pady=9,
            cursor="hand2",
        )

    def refresh(self) -> None:
        """Обновляет таблицу практических работ."""

        for item in self.tree.get_children():
            self.tree.delete(item)

        works = get_all_practical_works()
        query = self.search_var.get().strip().casefold()

        visible_count = 0

        for work in works:
            if query not in work.title.casefold():
                continue

            self.tree.insert(
                "",
                "end",
                iid=str(work.id),
                values=(
                    work.id,
                    work.title,
                    work.description or "—",
                ),
            )

            visible_count += 1

        self.status_label.configure(
            text=(
                f"Найдено работ: {visible_count} "
                f"из {len(works)}"
            )
        )

    def _get_selected_work(self) -> PracticalWork | None:
        """Получает выбранную практическую работу."""

        selected = self.tree.selection()

        if not selected:
            return None

        work_id = int(selected[0])

        return get_practical_work_by_id(work_id)

    def add_work_dialog(self) -> None:
        """Открывает форму добавления работы."""

        self._open_work_form()

    def edit_work_dialog(self) -> None:
        """Открывает форму редактирования работы."""

        work = self._get_selected_work()

        if work is None:
            messagebox.showwarning(
                "Выбор работы",
                "Сначала выберите практическую работу в таблице.",
            )
            return

        self._open_work_form(work)

    def _open_work_form(
        self,
        work: PracticalWork | None = None,
    ) -> None:
        """Открывает форму добавления или редактирования."""

        is_editing = work is not None

        dialog = tk.Toplevel(self)
        dialog.title(
            "Редактирование работы"
            if is_editing
            else "Добавление работы"
        )
        dialog.geometry("550x440")
        dialog.minsize(500, 400)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.configure(bg="#F1F5F9")

        tk.Label(
            dialog,
            text=(
                "Редактирование практической работы"
                if is_editing
                else "Новая практическая работа"
            ),
            font=("Arial", 18, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w", padx=25, pady=(25, 20))

        title_var = tk.StringVar(
            value=work.title if work else ""
        )

        tk.Label(
            dialog,
            text="Название работы *",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(0, 4))

        title_entry = tk.Entry(
            dialog,
            textvariable=title_var,
            font=("Arial", 11),
        )
        title_entry.pack(
            fill="x",
            padx=25,
            ipady=7,
        )

        tk.Label(
            dialog,
            text="Описание работы",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(15, 4))

        description_frame = tk.Frame(dialog, bg="#F1F5F9")
        description_frame.pack(
            fill="both",
            expand=True,
            padx=25,
        )

        description_text = tk.Text(
            description_frame,
            height=7,
            font=("Arial", 10),
            wrap="word",
            relief="solid",
            bd=1,
        )
        description_text.pack(
            side="left",
            fill="both",
            expand=True,
        )

        description_scrollbar = ttk.Scrollbar(
            description_frame,
            orient="vertical",
            command=description_text.yview,
        )
        description_scrollbar.pack(side="right", fill="y")

        description_text.configure(
            yscrollcommand=description_scrollbar.set,
        )

        if work is not None and work.description:
            description_text.insert(
                "1.0",
                work.description,
            )

        def save() -> None:
            """Проверяет и сохраняет практическую работу."""

            title = title_var.get().strip()
            description = description_text.get(
                "1.0",
                "end-1c",
            ).strip()

            if not title:
                messagebox.showerror(
                    "Ошибка",
                    "Укажите название практической работы.",
                    parent=dialog,
                )
                return

            new_work = PracticalWork(
                id=work.id if work else None,
                title=title,
                description=description or None,
            )

            if is_editing:
                success = update_practical_work(new_work)

                if not success:
                    messagebox.showwarning(
                        "Ошибка",
                        "Практическая работа не найдена.",
                        parent=dialog,
                    )
                    return
            else:
                add_practical_work(new_work)

            self.refresh()
            dialog.destroy()

        buttons = tk.Frame(dialog, bg="#F1F5F9")
        buttons.pack(fill="x", padx=25, pady=20)

        self._create_button(
            buttons,
            "Сохранить",
            save,
            "#2563EB",
        ).pack(side="left")

        self._create_button(
            buttons,
            "Отмена",
            dialog.destroy,
            "#64748B",
        ).pack(side="left", padx=10)

    def delete_selected_work(self) -> None:
        """Удаляет выбранную практическую работу."""

        work = self._get_selected_work()

        if work is None:
            messagebox.showwarning(
                "Выбор работы",
                "Сначала выберите практическую работу в таблице.",
            )
            return

        confirmed = messagebox.askyesno(
            "Удаление работы",
            (
                f"Удалить практическую работу «{work.title}»?\n\n"
                "Вместе с ней будут удалены все связанные оценки."
            ),
        )

        if not confirmed:
            return

        delete_practical_work(work.id)

        self.refresh()

        messagebox.showinfo(
            "Практические работы",
            "Практическая работа успешно удалена.",
        )
