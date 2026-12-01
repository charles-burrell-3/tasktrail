-- TaskTrail practice database, part 3: joins and aggregation.

.read sql/00-build.sql

-- A little more data, so the queries have something to chew on.
INSERT INTO projects (name, description, user_id) VALUES
    ('Garden', 'Spring planting', 2);

INSERT INTO tasks (title, notes, status, priority, due_date, project_id) VALUES
    ('Order seeds', NULL, 'todo', 1, '2026-12-05', 4),
    ('Build planter', 'Cedar boards', 'in_progress', 2, '2026-12-12', 4),
    ('Buy gloves', NULL, 'done', 3, '2026-11-20', 4);

-- shows tasks with associated projects
SELECT t.title, p.name AS project
FROM tasks AS t
JOIN projects AS p ON t.project_id = p.id
ORDER BY p.name, t.title;

-- shows tasks, projects and owners
SELECT t.title, p.name AS project, u.username AS owner
FROM tasks AS t
JOIN projects AS p ON t.project_id = p.id
JOIN users AS u ON p.user_id = u.id
ORDER BY u.username, p.name, t.title;

-- shows all projects belonging to grace
SELECT t.title, t.status
FROM tasks AS t
JOIN projects AS p ON t.project_id = p.id
JOIN users AS u ON p.user_id = u.id
WHERE u.username = 'grace'
ORDER BY t.title;

-- shows projects with no tasks
SELECT p.name
FROM projects AS p
LEFT JOIN tasks AS t ON t.project_id = p.id
WHERE t.id IS NULL;

-- shows number of tasks for each project
SELECT p.name, COUNT(t.id) AS task_count
FROM projects AS p
LEFT JOIN tasks AS t ON t.project_id = p.id
GROUP BY p.id, p.name
ORDER BY task_count DESC, p.name;

-- shows how many tasks are in each status
SELECT status, COUNT(*) AS how_many
FROM tasks
GROUP BY status
ORDER BY status;

-- shows how many users have more than 5 tasks assigned
SELECT u.username, COUNT(t.id) AS task_count
FROM users AS u
LEFT JOIN projects AS p ON p.user_id = u.id
LEFT JOIN tasks AS t ON t.project_id = p.id
GROUP BY u.id, u.username
HAVING COUNT(t.id) > 5;

-- shows all incomplete tasks that are due before 2026-12-10
SELECT t.title, t.due_date, p.name AS project
FROM tasks AS t
JOIN projects AS p ON t.project_id = p.id
WHERE t.status <> 'done'
  AND t.due_date < '2026-12-10'
ORDER BY t.due_date;