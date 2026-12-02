
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from models.group import Group
from repositories.group_repository import (
    add_group,
    delete_group,
    get_all_groups,
    update_group,
)


class GroupsPage(tk.Frame):
    """Страница управления учебными группами."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg="#F1F5F9")

        self._create_widgets()
        self.refresh()

    def _create_widgets(self) -> None:
        """Создаёт элементы страницы."""

        header = tk.Frame(self, bg="#F1F5F9")
        header.pack(fill="x", padx=35, pady=(30, 20))

        title = tk.Label(
            header,
            text="Учебные группы",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            header,
            text="Добавление, редактирование и удаление групп.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        )
        subtitle.pack(anchor="w", pady=(8, 0))

        toolbar = tk.Frame(self, bg="#F1F5F9")
        toolbar.pack(fill="x", padx=35, pady=(0, 15))

        self._create_button(
            toolbar,
            "Добавить группу",
            self.add_group_dialog,
            "#2563EB",
        ).pack(side="left", padx=(0, 8))

        self._create_button(
            toolbar,
            "Редактировать",
            self.edit_group_dialog,
            "#475569",
        ).pack(side="left", padx=8)

        self._create_button(
            toolbar,
            "Удалить",
            self.delete_selected_group,
            "#DC2626",
        ).pack(side="left", padx=8)

        self._create_button(
            toolbar,
            "Обновить",
            self.refresh,
            "#64748B",
        ).pack(side="left", padx=8)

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
            pady=(0, 30),
        )

        columns = (
            "id",
            "admission_year",
            "group_number",
            "subgroup_number",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=14,
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("admission_year", text="Год поступления")
        self.tree.heading("group_number", text="Номер группы")
        self.tree.heading("subgroup_number", text="Подгруппа")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("admission_year", width=160, anchor="center")
        self.tree.column("group_number", width=200)
        self.tree.column("subgroup_number", width=140, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10,
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=10,
        )

        self.status_label = tk.Label(
            self,
            text="",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#64748B",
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
            padx=15,
            pady=9,
            cursor="hand2",
        )

    def refresh(self) -> None:
        """Обновляет список групп."""

        for item in self.tree.get_children():
            self.tree.delete(item)

        groups = get_all_groups()

        for group in groups:
            self.tree.insert(
                "",
                "end",
                iid=str(group.id),
                values=(
                    group.id,
                    group.admission_year,
                    group.group_number,
                    group.subgroup_number,
                ),
            )

        self.status_label.pack(
            anchor="w",
            padx=35,
            pady=(0, 10),
        )

        self.status_label.configure(
            text=f"Всего групп: {len(groups)}"
        )

    def add_group_dialog(self) -> None:
        """Открывает форму добавления группы."""

        self._open_group_form()

    def edit_group_dialog(self) -> None:
        """Открывает форму редактирования группы."""

        group = self._get_selected_group()

        if group is None:
            messagebox.showwarning(
                "Выбор группы",
                "Сначала выберите группу в таблице.",
            )
            return

        self._open_group_form(group)

    def _get_selected_group(self) -> Group | None:
        """Возвращает выбранную в таблице группу."""

        selected = self.tree.selection()

        if not selected:
            return None

        values = self.tree.item(selected[0], "values")

        return Group(
            id=int(values[0]),
            admission_year=int(values[1]),
            group_number=values[2],
            subgroup_number=values[3],
        )

    def _open_group_form(
        self,
        group: Group | None = None,
    ) -> None:
        """Создаёт форму добавления или редактирования."""

        is_editing = group is not None

        dialog = tk.Toplevel(self)
        dialog.title(
            "Редактирование группы"
            if is_editing
            else "Добавление группы"
        )
        dialog.geometry("420x380")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.configure(bg="#F1F5F9")

        title = tk.Label(
            dialog,
            text=(
                "Редактирование группы"
                if is_editing
                else "Новая учебная группа"
            ),
            font=("Arial", 17, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        title.pack(anchor="w", padx=25, pady=(25, 20))

        year_var = tk.StringVar()
        group_var = tk.StringVar()
        subgroup_var = tk.StringVar()

        if group is not None:
            year_var.set(str(group.admission_year))
            group_var.set(group.group_number)
            subgroup_var.set(group.subgroup_number)

        fields = [
            ("Год поступления", year_var),
            ("Номер группы", group_var),
            ("Номер подгруппы", subgroup_var),
        ]

        for label_text, variable in fields:
            label = tk.Label(
                dialog,
                text=label_text,
                font=("Arial", 10),
                bg="#F1F5F9",
                fg="#334155",
            )
            label.pack(anchor="w", padx=25, pady=(5, 3))

            entry = tk.Entry(
                dialog,
                textvariable=variable,
                font=("Arial", 11),
            )
            entry.pack(fill="x", padx=25, ipady=7)

        def save() -> None:
            """Проверяет и сохраняет данные группы."""

            try:
                admission_year = int(year_var.get().strip())

            except ValueError:
                messagebox.showerror(
                    "Ошибка",
                    "Год поступления должен быть целым числом.",
                    parent=dialog,
                )
                return

            group_number = group_var.get().strip()
            subgroup_number = subgroup_var.get().strip()

            if not 1900 <= admission_year <= 2100:
                messagebox.showerror(
                    "Ошибка",
                    "Укажите корректный год поступления.",
                    parent=dialog,
                )
                return

            if not group_number or not subgroup_number:
                messagebox.showerror(
                    "Ошибка",
                    "Заполните все поля.",
                    parent=dialog,
                )
                return

            new_group = Group(
                admission_year=admission_year,
                group_number=group_number,
                subgroup_number=subgroup_number,
                id=group.id if group is not None else None,
            )

            try:
                if is_editing:
                    success = update_group(new_group)

                    if not success:
                        messagebox.showwarning(
                            "Ошибка",
                            "Группа не найдена.",
                            parent=dialog,
                        )
                        return
                else:
                    add_group(new_group)

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Ошибка",
                    "Группа с такими параметрами уже существует.",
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

    def delete_selected_group(self) -> None:
        """Удаляет выбранную группу."""

        group = self._get_selected_group()

        if group is None:
            messagebox.showwarning(
                "Выбор группы",
                "Сначала выберите группу в таблице.",
            )
            return

        confirmed = messagebox.askyesno(
            "Удаление группы",
            f"Удалить группу {group.group_number}?",
        )

        if not confirmed:
            return

        try:
            delete_group(group.id)

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Удаление невозможно",
                "В этой группе есть студенты.\n"
                "Сначала переместите или удалите их.",
            )
            return

        self.refresh()
        messagebox.showinfo(
            "Группы",
            "Группа успешно удалена.",
        )
