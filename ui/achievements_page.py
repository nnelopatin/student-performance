
from datetime import datetime, timezone
import tkinter as tk
import sqlite3
from tkinter import messagebox, ttk

from models.achievement import Achievement
from repositories.achievement_repository import (
    add_achievement,
    delete_achievement,
    get_all_achievements,
    get_achievement_by_id,
    update_achievement,
)
from repositories.student_repository import get_all_students


class AchievementsPage(tk.Frame):
    """Страница управления достижениями студентов."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self.search_var = tk.StringVar()
        self.student_options: dict[str, int] = {}
        self.student_names: dict[int, str] = {}

        self._create_widgets()

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh(),
        )

        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт элементы страницы достижений."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        tk.Label(
            header,
            text="Достижения студентов",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Добавление и управление достижениями студентов.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        ).pack(anchor="w", pady=(8, 0))

        # Поиск.
        search_frame = tk.Frame(self, bg="#F1F5F9")
        search_frame.pack(fill="x", padx=35, pady=(0, 15))

        tk.Label(
            search_frame,
            text="Поиск:",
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

        # Кнопки управления.
        toolbar = tk.Frame(self, bg="#F1F5F9")
        toolbar.pack(fill="x", padx=35, pady=(0, 15))

        buttons = [
            ("Добавить достижение", self.add_achievement_dialog, "#2563EB"),
            ("Редактировать", self.edit_achievement_dialog, "#475569"),
            ("Удалить", self.delete_selected_achievement, "#DC2626"),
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

        columns = (
            "id",
            "student",
            "title",
            "description",
            "created_at",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=14,
        )

        headings = {
            "id": "ID",
            "student": "Студент",
            "title": "Достижение",
            "description": "Описание",
            "created_at": "Дата добавления",
        }

        widths = {
            "id": 55,
            "student": 190,
            "title": 200,
            "description": 280,
            "created_at": 160,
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
                anchor="center" if column == "id" else "w",
            )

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

    @staticmethod
    def _format_date(value: str | None) -> str:
        """Преобразует время UTC в местное время компьютера."""

        if not value:
            return "—"

        try:
            date_value = datetime.fromisoformat(value)

            if date_value.tzinfo is None:
                date_value = date_value.replace(
                    tzinfo=timezone.utc
                )

            return date_value.astimezone().strftime(
                "%d.%m.%Y %H:%M:%S"
            )

        except ValueError:
            return value

    def refresh(self) -> None:
        """Обновляет таблицу достижений."""

        for item in self.tree.get_children():
            self.tree.delete(item)

        students = get_all_students()

        self.student_options = {
            f"{student.id} — {student.full_name}": student.id
            for student in students
            if student.id is not None
        }

        self.student_names = {
            student.id: student.full_name
            for student in students
        }

        achievements = get_all_achievements()

        query = self.search_var.get().strip().casefold()

        visible_count = 0

        for achievement in achievements:
            student_name = self.student_names.get(
                achievement.student_id,
                "Студент не найден",
            )

            if (
                query not in student_name.casefold()
                and query not in achievement.title.casefold()
            ):
                continue

            self.tree.insert(
                "",
                "end",
                iid=str(achievement.id),
                values=(
                    achievement.id,
                    student_name,
                    achievement.title,
                    achievement.description or "—",
                    self._format_date(achievement.created_at),
                ),
            )

            visible_count += 1

        self.status_label.configure(
            text=(
                f"Найдено достижений: {visible_count} "
                f"из {len(achievements)}"
            )
        )

    def _get_selected_achievement(self) -> Achievement | None:
        """Возвращает выбранное достижение."""

        selected = self.tree.selection()

        if not selected:
            return None

        return get_achievement_by_id(int(selected[0]))

    def add_achievement_dialog(self) -> None:
        """Открывает форму добавления достижения."""

        self._open_achievement_form()

    def edit_achievement_dialog(self) -> None:
        """Открывает форму редактирования достижения."""

        achievement = self._get_selected_achievement()

        if achievement is None:
            messagebox.showwarning(
                "Выбор достижения",
                "Сначала выберите достижение в таблице.",
            )
            return

        self._open_achievement_form(achievement)

    def _open_achievement_form(
        self,
        achievement: Achievement | None = None,
    ) -> None:
        """Создаёт форму добавления или редактирования."""

        is_editing = achievement is not None

        students = get_all_students()

        if not students:
            messagebox.showwarning(
                "Нет студентов",
                "Сначала добавьте хотя бы одного студента.",
            )
            return

        dialog = tk.Toplevel(self)
        dialog.title(
            "Редактирование достижения"
            if is_editing
            else "Добавление достижения"
        )
        dialog.geometry("550x500")
        dialog.minsize(500, 450)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.configure(bg="#F1F5F9")

        tk.Label(
            dialog,
            text=(
                "Редактирование достижения"
                if is_editing
                else "Новое достижение"
            ),
            font=("Arial", 19, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w", padx=25, pady=(25, 20))

        # Выбор студента.
        tk.Label(
            dialog,
            text="Студент *",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(0, 4))

        student_combo = ttk.Combobox(
            dialog,
            values=list(self.student_options.keys()),
            state="readonly",
            font=("Arial", 10),
        )
        student_combo.pack(fill="x", padx=25, ipady=5)

        if achievement is not None:
            for label, student_id in self.student_options.items():
                if student_id == achievement.student_id:
                    student_combo.set(label)
                    break

            student_combo.configure(state="disabled")

        # Название достижения.
        title_var = tk.StringVar(
            value=achievement.title if achievement else ""
        )

        tk.Label(
            dialog,
            text="Название достижения *",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(15, 4))

        tk.Entry(
            dialog,
            textvariable=title_var,
            font=("Arial", 11),
        ).pack(fill="x", padx=25, ipady=7)

        # Описание.
        tk.Label(
            dialog,
            text="Описание",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(15, 4))

        description_text = tk.Text(
            dialog,
            height=6,
            font=("Arial", 10),
            wrap="word",
            relief="solid",
            bd=1,
        )
        description_text.pack(
            fill="both",
            expand=True,
            padx=25,
        )

        if achievement is not None and achievement.description:
            description_text.insert(
                "1.0",
                achievement.description,
            )

        def save() -> None:
            """Проверяет и сохраняет достижение."""

            title = title_var.get().strip()

            description = description_text.get(
                "1.0",
                "end-1c",
            ).strip()

            if not title:
                messagebox.showerror(
                    "Ошибка",
                    "Укажите название достижения.",
                    parent=dialog,
                )
                return

            if is_editing:
                new_achievement = Achievement(
                    id=achievement.id,
                    student_id=achievement.student_id,
                    title=title,
                    description=description or None,
                    created_at=achievement.created_at,
                )

            else:
                student_label = student_combo.get()

                if student_label not in self.student_options:
                    messagebox.showerror(
                        "Ошибка",
                        "Выберите студента.",
                        parent=dialog,
                    )
                    return

                new_achievement = Achievement(
                    student_id=self.student_options[student_label],
                    title=title,
                    description=description or None,
                )

            try:
                if is_editing:
                    success = update_achievement(new_achievement)

                    if not success:
                        messagebox.showwarning(
                            "Ошибка",
                            "Достижение не найдено.",
                            parent=dialog,
                        )
                        return
                else:
                    add_achievement(new_achievement)

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось сохранить достижение.",
                    parent=dialog,
                )
                return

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

    def delete_selected_achievement(self) -> None:
        """Удаляет выбранное достижение."""

        achievement = self._get_selected_achievement()

        if achievement is None:
            messagebox.showwarning(
                "Выбор достижения",
                "Сначала выберите достижение в таблице.",
            )
            return

        confirmed = messagebox.askyesno(
            "Удаление достижения",
            (
                f"Удалить достижение «{achievement.title}»?\n\n"
                "Это действие нельзя отменить."
            ),
        )

        if not confirmed:
            return

        success = delete_achievement(achievement.id)

        if success:
            self.refresh()

            messagebox.showinfo(
                "Достижения",
                "Достижение успешно удалено.",
            )
