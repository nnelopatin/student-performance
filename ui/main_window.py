
from ui.dashboard_page import DashboardPage
from ui.students_page import StudentsPage
from ui.works_page import WorksPage
from ui.groups_page import GroupsPage
from ui.grades_page import GradesPage
from ui.achievements_page import AchievementsPage
from ui.performance_page import PerformancePage
from ui.statistics_page import StatisticsPage
import tkinter as tk


class MainWindow(tk.Tk):
    """Главное окно системы учёта успеваемости."""

    def __init__(self) -> None:
        super().__init__()

        self.title("Student Performance")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self.configure(bg="#F1F5F9")

        self.current_page = "Главная"
        self.navigation_buttons = {}

        self._create_layout()
        self.show_page("Главная")

    def _create_layout(self) -> None:
        """Создаёт основную структуру окна."""

        # Боковая панель.
        self.sidebar = tk.Frame(
            self,
            bg="#172338",
            width=230,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Рабочая область.
        self.content = tk.Frame(
            self,
            bg="#F1F5F9",
        )
        self.content.pack(
            side="right",
            fill="both",
            expand=True,
        )

        self._create_sidebar()

    def _create_sidebar(self) -> None:
        """Создаёт боковую панель навигации."""

        logo = tk.Label(
            self.sidebar,
            text="Student Performance",
            font=("Arial", 16, "bold"),
            bg="#172338",
            fg="#FFFFFF",
            pady=30,
        )
        logo.pack(fill="x")

        separator = tk.Frame(
            self.sidebar,
            bg="#34445C",
            height=1,
        )
        separator.pack(fill="x", padx=15, pady=5)

        pages = [
            ("Главная", "Панель управления"),
            ("Студенты", "Управление студентами"),
            ("Группы", "Управление группами"),
            ("Практические работы", "Управление практическими работами"),
            ("Оценки", "Управление оценками"),
            ("Достижения", "Достижения студентов"),
            ("Статистика", "Статистика успеваемости"),
            ("Успеваемость", "Сводная таблица успеваемости"),
        ]

        for page_name, _ in pages:
            button = tk.Button(
                self.sidebar,
                text=page_name,
                font=("Arial", 11),
                bg="#172338",
                fg="#CBD5E1",
                activebackground="#263A57",
                activeforeground="#FFFFFF",
                relief="flat",
                bd=0,
                anchor="w",
                padx=25,
                pady=14,
                cursor="hand2",
                command=lambda name=page_name: self.show_page(name),
            )

            button.pack(fill="x", padx=8, pady=2)

            self.navigation_buttons[page_name] = button

    def show_page(self, page_name: str) -> None:
        """Отображает выбранный раздел приложения."""

        self.current_page = page_name

        # Очищаем предыдущую страницу.
        for widget in self.content.winfo_children():
            widget.destroy()

        # Обновляем оформление кнопок навигации.
        for name, button in self.navigation_buttons.items():
            if name == page_name:
                button.configure(
                    bg="#2563EB",
                    fg="#FFFFFF",
                )
            else:
                button.configure(
                    bg="#172338",
                    fg="#CBD5E1",
                )

        # Для главной страницы создаём панель статистики.
        if page_name == "Главная":
            dashboard = DashboardPage(self.content)
            dashboard.pack(fill="both", expand=True)
            return

        if page_name == "Группы":
            groups_page = GroupsPage(self.content)
            groups_page.pack(fill="both", expand=True)
            return

        if page_name == "Студенты":
            students_page = StudentsPage(self.content)
            students_page.pack(fill="both", expand=True)
            return

        if page_name == "Практические работы":
            works_page = WorksPage(self.content)
            works_page.pack(fill="both", expand=True)
            return

        if page_name == "Оценки":
            grades_page = GradesPage(self.content)
            grades_page.pack(fill="both", expand=True)
            return

        if page_name == "Достижения":
            achievements_page = AchievementsPage(self.content)
            achievements_page.pack(fill="both", expand=True)
            return

        if page_name == "Успеваемость":
            performance_page = PerformancePage(self.content)
            performance_page.pack(fill="both", expand=True)
            return

        if page_name == "Статистика":
            statistics_page = StatisticsPage(self.content)
            statistics_page.pack(fill="both", expand=True)
            return

        # Описания остальных разделов.
        descriptions = {
            "Студенты": "Здесь будет управление студентами.",
            "Группы": "Здесь будет управление учебными группами.",
            "Практические работы": (
                "Здесь будет управление практическими работами."
            ),
            "Оценки": "Здесь будет выставление и просмотр оценок.",
            "Статистика": "Здесь будет статистика успеваемости.",
        }

        # Заголовок страницы.
        title = tk.Label(
            self.content,
            text=page_name,
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#172338",
        )
        title.pack(
            anchor="w",
            padx=35,
            pady=(35, 10),
        )

        # Описание текущего раздела.
        description = tk.Label(
            self.content,
            text=descriptions[page_name],
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B",
        )
        description.pack(
            anchor="w",
            padx=37,
        )

        # Временная информационная область.
        message = tk.Label(
            self.content,
            text="Раздел находится в разработке.",
            font=("Arial", 14),
            bg="#FFFFFF",
            fg="#64748B",
            padx=40,
            pady=35,
        )
        message.pack(
            fill="x",
            padx=35,
            pady=35,
        )
