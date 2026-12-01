-- TaskTrail practice database, part 2: constraints, updates and deletes.

.headers on
.mode column

-- SQLite only enforces foreign keys if you ask it to, every time you connect.
PRAGMA foreign_keys = ON;

-- ===== Part 1: build the tables, with rules =====

DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS projects;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id            INTEGER PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    username      TEXT NOT NULL,
    password_hash TEXT NOT NULL
);

CREATE TABLE projects (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    description TEXT,
    user_id     INTEGER NOT NULL REFERENCES users (id),
    CONSTRAINT name_length        CHECK (length(name) BETWEEN 1 AND 80),
    CONSTRAINT description_length CHECK (length(description) <= 500)
);

CREATE TABLE tasks (
    id         INTEGER PRIMARY KEY,
    title      TEXT NOT NULL,
    notes      TEXT,
    status     TEXT NOT NULL DEFAULT 'todo',
    priority   INTEGER NOT NULL DEFAULT 2,
    due_date   TEXT,
    project_id INTEGER NOT NULL REFERENCES projects (id) ON DELETE CASCADE,
    CONSTRAINT title_length   CHECK (length(title) BETWEEN 1 AND 100),
    CONSTRAINT valid_status   CHECK (status IN ('todo', 'in_progress', 'done')),
    CONSTRAINT valid_priority CHECK (priority BETWEEN 1 AND 3)
);

INSERT INTO users (email, username, password_hash) VALUES
    ('ada@example.com', 'ada', 'not-a-real-hash'),
    ('grace@example.com', 'grace', 'not-a-real-hash');

INSERT INTO projects (name, description, user_id) VALUES
    ('Learn Flask', 'Work through the course', 1),
    ('Plan the holidays', 'Everything for the end of the year', 1),
    ('Empty project', 'A project with no tasks yet', 2);

INSERT INTO tasks (title, notes, status, priority, due_date, project_id) VALUES
    ('Finish Module 2', NULL, 'done', 1, '2026-12-01', 1),
    ('Learn Jinja', 'Templates and inheritance', 'in_progress', 1, '2026-12-08', 1),
    ('Try Bootstrap', NULL, 'todo', 2, '2026-12-15', 1),
    ('Buy gifts', 'Don''t forget the neighbours', 'todo', 2, '2026-12-20', 2),
    ('Book travel', NULL, 'done', 1, '2026-11-30', 2),
    ('Write thank-you notes', NULL, 'todo', 3, NULL, 2);

-- ===== Part 2: updates and deletes (each one is rolled back) =====

-- Mark "Learn Jinja" as done.
BEGIN;
UPDATE tasks SET status = 'done' WHERE title = 'Learn Jinja';
SELECT changes() AS rows_changed;
SELECT id, title, status FROM tasks WHERE id = 2;
ROLLBACK;

BEGIN;
UPDATE tasks SET due_date = '2026-12-22', notes = NULL WHERE title = 'Buy gifts';
SELECT title, due_date, notes FROM tasks WHERE id = 4;
ROLLBACK;

BEGIN;
UPDATE tasks SET priority = priority + 1 WHERE project_id = 1 AND status = 'todo';
ROLLBACK;

BEGIN;
DELETE FROM tasks WHERE title = 'Write thank-you notes';
SELECT COUNT(*) FROM tasks;
ROLLBACK;

BEGIN;
DELETE FROM projects WHERE id = 2;
SELECT COUNT(*) FROM tasks;
ROLLBACK;