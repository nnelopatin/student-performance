
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timezone

from models.grade import Grade
from repositories.grade_repository import (
    delete_grade,
    get_all_grades,
    get_grade_by_id,
)
from repositories.student_repository import get_all_students
from repositories.work_repository import get_all_practical_works
from services.grade_service import (
    create_grade,
    update_grade_score,
)


class GradesPage(tk.Frame):
    """Страница управления оценками студентов."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self.search_var = tk.StringVar()
        self.student_options: dict[str, int] = {}
        self.work_options: dict[str, int] = {}

        self._create_widgets()

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh(),
        )

        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт элементы страницы оценок."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        tk.Label(
            header,
            text="Оценки студентов",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Выставление и просмотр результатов практических работ.",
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
            ("Выставить оценку", self.add_grade_dialog, "#2563EB"),
            ("Редактировать", self.edit_grade_dialog, "#475569"),
            ("Удалить", self.delete_selected_grade, "#DC2626"),
            ("Обновить", self.refresh, "#64748B"),
        ]

        for text, command, color in buttons:
            self._create_button(
                toolbar,
                text,
                command,
                color,
            ).pack(side="left", padx=(0, 8))

        # Таблица оценок.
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
            "work",
            "score",
            "submitted_at",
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
            "work": "Практическая работа",
            "score": "Балл",
            "submitted_at": "Дата сдачи",
        }

        widths = {
            "id": 55,
            "student": 210,
            "work": 260,
            "score": 80,
            "submitted_at": 180,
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
                anchor="center" if column in ("id", "score") else "w",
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
    def _format_submitted_at(value: str | None) -> str:
        """Преобразует время UTC в местное время компьютера."""

        if not value:
            return "—"

        try:
            submitted_at = datetime.fromisoformat(value)

            # SQLite хранит CURRENT_TIMESTAMP без указания часового пояса.
            # Считаем такое время временем UTC.
            if submitted_at.tzinfo is None:
                submitted_at = submitted_at.replace(
                    tzinfo=timezone.utc
                )

            # Переводим UTC в местное время компьютера.
            local_time = submitted_at.astimezone()

            return local_time.strftime("%d.%m.%Y %H:%M:%S")

        except ValueError:
            return value

    def refresh(self) -> None:
        """Обновляет таблицу оценок."""

        for item in self.tree.get_children():
            self.tree.delete(item)

        # Загружаем студентов и практические работы.
        students = get_all_students()
        works = get_all_practical_works()

        self.student_options = {
            f"{student.id} — {student.full_name}": student.id
            for student in students
            if student.id is not None
        }

        self.work_options = {
            f"{work.id} — {work.title}": work.id
            for work in works
            if work.id is not None
        }

        student_names = {
            student.id: student.full_name
            for student in students
        }

        work_names = {
            work.id: work.title
            for work in works
        }

        grades = get_all_grades()
        query = self.search_var.get().strip().casefold()

        visible_count = 0

        for grade in grades:
            student_name = student_names.get(
                grade.student_id,
                "Студент не найден",
            )

            work_title = work_names.get(
                grade.work_id,
                "Работа не найдена",
            )

            if (
                query not in student_name.casefold()
                and query not in work_title.casefold()
            ):
                continue

            self.tree.insert(
                "",
                "end",
                iid=str(grade.id),
                values=(
                    grade.id,
                    student_name,
                    work_title,
                    grade.score,
                    self._format_submitted_at(grade.submitted_at),
                ),
            )

            visible_count += 1

        self.status_label.configure(
            text=(
                f"Найдено оценок: {visible_count} "
                f"из {len(grades)}"
            )
        )

    def _get_selected_grade(self) -> Grade | None:
        """Получает выбранную оценку."""

        selected = self.tree.selection()

        if not selected:
            return None

        return get_grade_by_id(int(selected[0]))

    def add_grade_dialog(self) -> None:
        """Открывает форму выставления оценки."""

        self._open_grade_form()

    def edit_grade_dialog(self) -> None:
        """Открывает форму редактирования оценки."""

        grade = self._get_selected_grade()

        if grade is None:
            messagebox.showwarning(
                "Выбор оценки",
                "Сначала выберите оценку в таблице.",
            )
            return

        self._open_grade_form(grade)

    def _open_grade_form(
        self,
        grade: Grade | None = None,
    ) -> None:
        """Создаёт форму добавления или редактирования оценки."""

        is_editing = grade is not None

        students = get_all_students()
        works = get_all_practical_works()

        if not students:
            messagebox.showwarning(
                "Нет студентов",
                "Сначала добавьте хотя бы одного студента.",
            )
            return

        if not works:
            messagebox.showwarning(
                "Нет практических работ",
                "Сначала добавьте практическую работу.",
            )
            return

        dialog = tk.Toplevel(self)
        dialog.title(
            "Редактирование оценки"
            if is_editing
            else "Выставление оценки"
        )
        dialog.geometry("520x440")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.configure(bg="#F1F5F9")

        tk.Label(
            dialog,
            text=(
                "Редактирование оценки"
                if is_editing
                else "Новая оценка"
            ),
            font=("Arial", 19, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        ).pack(anchor="w", padx=25, pady=(25, 20))

        # Выбор студента.
        tk.Label(
            dialog,
            text="Студент",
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

        # Выбор практической работы.
        tk.Label(
            dialog,
            text="Практическая работа",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(15, 4))

        work_combo = ttk.Combobox(
            dialog,
            values=list(self.work_options.keys()),
            state="readonly",
            font=("Arial", 10),
        )
        work_combo.pack(fill="x", padx=25, ipady=5)

        # Поле оценки.
        tk.Label(
            dialog,
            text="Балл (от 0 до 100)",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(15, 4))

        score_var = tk.StringVar(
            value=str(grade.score) if grade else ""
        )

        score_entry = tk.Entry(
            dialog,
            textvariable=score_var,
            font=("Arial", 12),
        )
        score_entry.pack(fill="x", padx=25, ipady=7)

        if grade is not None:
            for label, student_id in self.student_options.items():
                if student_id == grade.student_id:
                    student_combo.set(label)
                    break

            for label, work_id in self.work_options.items():
                if work_id == grade.work_id:
                    work_combo.set(label)
                    break

            # При редактировании меняется только балл.
            student_combo.configure(state="disabled")
            work_combo.configure(state="disabled")

        def save() -> None:
            """Проверяет и сохраняет оценку."""

            try:
                score = int(score_var.get().strip())

            except ValueError:
                messagebox.showerror(
                    "Ошибка",
                    "Введите целое число от 0 до 100.",
                    parent=dialog,
                )
                return

            if not 0 <= score <= 100:
                messagebox.showerror(
                    "Ошибка",
                    "Оценка должна находиться от 0 до 100.",
                    parent=dialog,
                )
                return

            try:
                if is_editing:
                    success = update_grade_score(
                        grade.id,
                        score,
                    )

                    if not success:
                        messagebox.showwarning(
                            "Ошибка",
                            "Оценка не найдена.",
                            parent=dialog,
                        )
                        return

                else:
                    student_label = student_combo.get()
                    work_label = work_combo.get()

                    if student_label not in self.student_options:
                        messagebox.showerror(
                            "Ошибка",
                            "Выберите студента.",
                            parent=dialog,
                        )
                        return

                    if work_label not in self.work_options:
                        messagebox.showerror(
                            "Ошибка",
                            "Выберите практическую работу.",
                            parent=dialog,
                        )
                        return

                    create_grade(
                        Grade(
                            student_id=self.student_options[
                                student_label
                            ],
                            work_id=self.work_options[work_label],
                            score=score,
                        )
                    )

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Невозможно выставить оценку",
                    (
                        "Оценка за эту практическую работу "
                        "этому студенту уже существует.\n\n"
                        "Для изменения существующей оценки "
                        "используйте кнопку «Редактировать»."
                    ),
                    parent=dialog,
                )
                return

            except ValueError as error:
                messagebox.showerror(
                    "Ошибка",
                    str(error),
                    parent=dialog,
                )
                return

            self.refresh()
            dialog.destroy()

        buttons = tk.Frame(dialog, bg="#F1F5F9")
        buttons.pack(fill="x", padx=25, pady=25)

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

    def delete_selected_grade(self) -> None:
        """Удаляет выбранную оценку."""

        grade = self._get_selected_grade()

        if grade is None:
            messagebox.showwarning(
                "Выбор оценки",
                "Сначала выберите оценку в таблице.",
            )
            return

        confirmed = messagebox.askyesno(
            "Удаление оценки",
            (
                f"Удалить оценку {grade.score} баллов?\n\n"
                "Это действие нельзя отменить."
            ),
        )

        if not confirmed:
            return

        success = delete_grade(grade.id)

        if success:
            self.refresh()

            messagebox.showinfo(
                "Оценки",
                "Оценка успешно удалена.",
            )
