-- TaskTrail practice database, part 2: constraints, updates and deletes.

.read sql/00-build.sql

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