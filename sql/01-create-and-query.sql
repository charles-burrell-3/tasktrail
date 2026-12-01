-- TaskTrail practice database, part 1: create tables and query them.

DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS projects;

CREATE TABLE projects (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    description TEXT
);

CREATE TABLE tasks (
    id          INTEGER PRIMARY KEY,
    title       TEXT NOT NULL,
    notes       TEXT,
    status      TEXT NOT NULL,
    priority    INTEGER NOT NULL,
    due_date    TEXT,
    project_id  INTEGER NOT NULL
);

INSERT INTO projects (name, description) VALUES
    ('Learn Flask', 'Work through the course'),
    ('Plan the holidays', 'Everything for the end of the year'),
    ('Empty project', 'A project with no tasks yet');

INSERT INTO tasks (title, notes, status, priority, due_date, project_id) VALUES
    ('Finish Module 2', NULL, 'done', 1, '2026-12-01', 1),
    ('Learn Jinja', 'Templates and inheritance', 'in_progress', 1, '2026-12-08', 1),
    ('Try Bootstrap', NULL, 'todo', 2, '2026-12-15', 1),
    ('Buy gifts', 'Don''t forget the neighbours', 'todo', 2, '2026-12-20', 2),
    ('Book travel', NULL, 'done', 1, '2026-11-30', 2),
    ('Write thank-you notes', NULL, 'todo', 3, NULL, 2);