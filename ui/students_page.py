
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from models.student import Student
from repositories.group_repository import get_all_groups
from repositories.student_repository import (
    add_student,
    delete_student,
    get_all_students,
    get_student_by_id,
    update_student,
)


class StudentsPage(tk.Frame):
    """Страница управления студентами."""

    STUDY_FORMS = ("Очная", "Заочная", "Очно-заочная")

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self.search_var = tk.StringVar()
        self.group_options: dict[str, int] = {}
        self.group_names: dict[int, str] = {}

        self._create_widgets()

        self.search_var.trace_add(
            "write",
            lambda *_: self.refresh(),
        )

        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт элементы страницы студентов."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        title = tk.Label(
            header,
            text="Студенты",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            header,
            text="Добавление, редактирование и просмотр студентов.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        )
        subtitle.pack(anchor="w", pady=(8, 0))

        # Панель поиска.
        search_frame = tk.Frame(self, bg="#F1F5F9")
        search_frame.pack(fill="x", padx=35, pady=(0, 15))

        tk.Label(
            search_frame,
            text="Поиск по ФИО:",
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

        self._enable_entry_context_menu(search_entry)

        # Панель кнопок.
        toolbar = tk.Frame(self, bg="#F1F5F9")
        toolbar.pack(fill="x", padx=35, pady=(0, 15))

        buttons = [
            ("Добавить студента", self.add_student_dialog, "#2563EB"),
            ("Редактировать", self.edit_student_dialog, "#475569"),
            ("Удалить", self.delete_selected_student, "#DC2626"),
            ("Обновить", self.refresh, "#64748B"),
        ]

        for text, command, color in buttons:
            self._create_button(
                toolbar,
                text,
                command,
                color,
            ).pack(side="left", padx=(0, 8))

        # Таблица студентов.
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
            "full_name",
            "group",
            "study_form",
            "vk_url",
            "git_url",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=14,
        )

        headings = {
            "id": "ID",
            "full_name": "ФИО",
            "group": "Группа",
            "study_form": "Форма обучения",
            "vk_url": "ВКонтакте",
            "git_url": "GitHub / GitLab",
        }

        widths = {
            "id": 55,
            "full_name": 190,
            "group": 150,
            "study_form": 120,
            "vk_url": 170,
            "git_url": 170,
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

        # Строка состояния.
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
    def _enable_entry_context_menu(entry: tk.Entry) -> None:
        """Добавляет контекстное меню и горячие клавиши."""

        context_menu = tk.Menu(entry, tearoff=0)

        context_menu.add_command(
            label="Вырезать",
            command=lambda: entry.event_generate("<<Cut>>"),
        )

        context_menu.add_command(
            label="Копировать",
            command=lambda: entry.event_generate("<<Copy>>"),
        )

        context_menu.add_command(
            label="Вставить",
            command=lambda: entry.event_generate("<<Paste>>"),
        )

        context_menu.add_separator()

        context_menu.add_command(
            label="Выделить всё",
            command=lambda: entry.selection_range(0, tk.END),
        )

        def show_context_menu(event) -> None:
            """Показывает контекстное меню."""

            entry.focus_set()

            context_menu.tk_popup(
                event.x_root,
                event.y_root,
            )

        def handle_control_key(event):
            """Обрабатывает Ctrl+C, Ctrl+V и Ctrl+X."""

            shortcuts = {
                86: "<<Paste>>",
                67: "<<Copy>>",
                88: "<<Cut>>",
            }

            virtual_event = shortcuts.get(event.keycode)

            if virtual_event is not None:
                event.widget.event_generate(virtual_event)
                return "break"

            return None

        entry.bind("<Button-3>", show_context_menu)

        # Обработка сочетаний независимо от раскладки.
        entry.bind("<Control-KeyPress>", handle_control_key)

        # Дополнительный способ вставки.
        entry.bind(
            "<Shift-Insert>",
            lambda event: (
                entry.event_generate("<<Paste>>"),
                "break",
            )[1],
        )

        def show_context_menu(event) -> None:
            """Показывает меню при нажатии правой кнопкой мыши."""

            entry.focus_set()

            context_menu.tk_popup(
                event.x_root,
                event.y_root,
            )

        entry.bind("<Button-3>", show_context_menu)

        entry.bind(
            "<Control-v>",
            lambda event: (
                entry.event_generate("<<Paste>>"),
                "break",
            )[1],
        )

        entry.bind(
            "<Control-V>",
            lambda event: (
                entry.event_generate("<<Paste>>"),
                "break",
            )[1],
        )

        entry.bind(
            "<Shift-Insert>",
            lambda event: (
                entry.event_generate("<<Paste>>"),
                "break",
            )[1],
        )

    @staticmethod
    def _format_group(group) -> str:
        """Формирует название учебной группы для интерфейса."""

        return (
            f"{group.admission_year} — "
            f"{group.group_number} — "
            f"подгруппа {group.subgroup_number}"
        )

    def refresh(self) -> None:
        """Обновляет таблицу студентов."""

        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получаем актуальные группы.
        groups = get_all_groups()

        self.group_options = {
            self._format_group(group): group.id
            for group in groups
            if group.id is not None
        }

        self.group_names = {
            group.id: self._format_group(group)
            for group in groups
            if group.id is not None
        }

        students = get_all_students()

        query = self.search_var.get().strip().casefold()

        visible_count = 0

        for student in students:
            # Фильтрация по ФИО.
            if query not in student.full_name.casefold():
                continue

            group_name = self.group_names.get(
                student.group_id,
                "Группа не найдена",
            )

            self.tree.insert(
                "",
                "end",
                iid=str(student.id),
                values=(
                    student.id,
                    student.full_name,
                    group_name,
                    student.study_form,
                    student.vk_url or "—",
                    student.git_url or "—",
                ),
            )

            visible_count += 1

        self.status_label.configure(
            text=(
                f"Найдено студентов: {visible_count} "
                f"из {len(students)}"
            )
        )

    def _get_selected_student(self) -> Student | None:
        """Возвращает выбранного студента."""

        selected = self.tree.selection()

        if not selected:
            return None

        student_id = int(selected[0])

        return get_student_by_id(student_id)

    def add_student_dialog(self) -> None:
        """Открывает форму добавления студента."""

        self._open_student_form()

    def edit_student_dialog(self) -> None:
        """Открывает форму редактирования студента."""

        student = self._get_selected_student()

        if student is None:
            messagebox.showwarning(
                "Выбор студента",
                "Сначала выберите студента в таблице.",
            )
            return

        self._open_student_form(student)

    def _open_student_form(
        self,
        student: Student | None = None,
    ) -> None:
        """Открывает форму добавления или редактирования."""

        is_editing = student is not None

        groups = get_all_groups()

        if not groups:
            messagebox.showwarning(
                "Нет учебных групп",
                "Сначала создайте хотя бы одну учебную группу.",
            )
            return

        dialog = tk.Toplevel(self)
        dialog.title(
            "Редактирование студента"
            if is_editing
            else "Добавление студента"
        )
        dialog.geometry("520x590")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.configure(bg="#F1F5F9")

        heading = tk.Label(
            dialog,
            text=(
                "Редактирование студента"
                if is_editing
                else "Новый студент"
            ),
            font=("Arial", 19, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        heading.pack(anchor="w", padx=25, pady=(25, 20))

        full_name_var = tk.StringVar(
            value=student.full_name if student else ""
        )

        group_var = tk.StringVar()

        study_form_var = tk.StringVar(
            value=student.study_form if student else "Очная"
        )

        vk_url_var = tk.StringVar(
            value=student.vk_url or "" if student else ""
        )

        git_url_var = tk.StringVar(
            value=student.git_url or "" if student else ""
        )

        # Поле ФИО.
        tk.Label(
            dialog,
            text="ФИО студента *",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(0, 4))

        full_name_entry = tk.Entry(
            dialog,
            textvariable=full_name_var,
            font=("Arial", 11),
        )
        full_name_entry.pack(fill="x", padx=25, ipady=6)

        self._enable_entry_context_menu(full_name_entry)

        # Выбор группы.
        tk.Label(
            dialog,
            text="Учебная группа *",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(12, 4))

        group_combo = ttk.Combobox(
            dialog,
            textvariable=group_var,
            values=list(self.group_options.keys()),
            state="readonly",
            font=("Arial", 10),
        )
        group_combo.pack(fill="x", padx=25, ipady=5)

        if student is not None:
            for label, group_id in self.group_options.items():
                if group_id == student.group_id:
                    group_var.set(label)
                    break

        # Выбор формы обучения.
        tk.Label(
            dialog,
            text="Форма обучения *",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#334155",
        ).pack(anchor="w", padx=25, pady=(12, 4))

        study_forms = list(self.STUDY_FORMS)

        if student and student.study_form not in study_forms:
            study_forms.append(student.study_form)

        study_combo = ttk.Combobox(
            dialog,
            textvariable=study_form_var,
            values=study_forms,
            state="readonly",
            font=("Arial", 10),
        )
        study_combo.pack(fill="x", padx=25, ipady=5)

        # Ссылки на социальные профили.
        fields = [
            ("Ссылка на ВКонтакте", vk_url_var),
            ("Ссылка на GitHub / GitLab", git_url_var),
        ]

        for label_text, variable in fields:
            tk.Label(
                dialog,
                text=label_text,
                font=("Arial", 10),
                bg="#F1F5F9",
                fg="#334155",
            ).pack(anchor="w", padx=25, pady=(12, 4))

            entry = tk.Entry(
                dialog,
                textvariable=variable,
                font=("Arial", 11),
            )
            entry.pack(fill="x", padx=25, ipady=6)

            self._enable_entry_context_menu(entry)

        def save() -> None:
            """Проверяет и сохраняет информацию о студенте."""

            full_name = full_name_var.get().strip()
            group_label = group_var.get()
            study_form = study_form_var.get()

            if not full_name:
                messagebox.showerror(
                    "Ошибка",
                    "Укажите ФИО студента.",
                    parent=dialog,
                )
                return

            if group_label not in self.group_options:
                messagebox.showerror(
                    "Ошибка",
                    "Выберите учебную группу.",
                    parent=dialog,
                )
                return

            if not study_form:
                messagebox.showerror(
                    "Ошибка",
                    "Выберите форму обучения.",
                    parent=dialog,
                )
                return

            new_student = Student(
                id=student.id if student else None,
                full_name=full_name,
                group_id=self.group_options[group_label],
                study_form=study_form,
                vk_url=vk_url_var.get().strip() or None,
                git_url=git_url_var.get().strip() or None,
            )

            try:
                if is_editing:
                    success = update_student(new_student)

                    if not success:
                        messagebox.showwarning(
                            "Ошибка",
                            "Студент не найден.",
                            parent=dialog,
                        )
                        return
                else:
                    add_student(new_student)

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Ошибка",
                    "Не удалось сохранить студента. "
                    "Проверьте выбранную группу.",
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

    def delete_selected_student(self) -> None:
        """Удаляет выбранного студента."""

        student = self._get_selected_student()

        if student is None:
            messagebox.showwarning(
                "Выбор студента",
                "Сначала выберите студента в таблице.",
            )
            return

        confirmed = messagebox.askyesno(
            "Удаление студента",
            (
                f"Удалить студента {student.full_name}?\n\n"
                "Вместе со студентом будут удалены его оценки "
                "и достижения."
            ),
        )

        if not confirmed:
            return

        success = delete_student(student.id)

        if success:
            self.refresh()

            messagebox.showinfo(
                "Студенты",
                "Студент успешно удалён.",
            )
