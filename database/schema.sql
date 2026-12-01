
-- Таблица учебных групп
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_year INTEGER NOT NULL,
    group_number TEXT NOT NULL,
    subgroup_number TEXT NOT NULL,

    UNIQUE (admission_year, group_number, subgroup_number)
);

-- Таблица студентов
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    group_id INTEGER NOT NULL,
    study_form TEXT NOT NULL,
    vk_url TEXT,
    git_url TEXT,

    FOREIGN KEY (group_id)
        REFERENCES groups(id)
        ON DELETE RESTRICT
);

-- Таблица практических работ
CREATE TABLE IF NOT EXISTS practical_works (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT
);

-- Таблица оценок
CREATE TABLE IF NOT EXISTS grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    work_id INTEGER NOT NULL,
    score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
    submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE CASCADE,

    FOREIGN KEY (work_id)
        REFERENCES practical_works(id)
        ON DELETE CASCADE,

    UNIQUE (student_id, work_id)
);

-- Таблица достижений
CREATE TABLE IF NOT EXISTS achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
        REFERENCES students(id)
        ON DELETE CASCADE
);

-- Индексы для ускорения поиска
CREATE INDEX IF NOT EXISTS idx_students_full_name
    ON students(full_name);

CREATE INDEX IF NOT EXISTS idx_students_group_id
    ON students(group_id);

CREATE INDEX IF NOT EXISTS idx_grades_student_id
    ON grades(student_id);

CREATE INDEX IF NOT EXISTS idx_achievements_student_id
    ON achievements(student_id);
