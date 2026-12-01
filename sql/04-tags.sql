-- TaskTrail practice database, part 4: tags (many-to-many) and indexes.

.read sql/00-build.sql

CREATE TABLE tags (
    id      INTEGER PRIMARY KEY,
    name    TEXT NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    CONSTRAINT name_length CHECK (length(name) BETWEEN 1 AND 30),
    UNIQUE (user_id, name)
);

CREATE TABLE task_tags (
    task_id INTEGER NOT NULL REFERENCES tasks (id) ON DELETE CASCADE,
    tag_id  INTEGER NOT NULL REFERENCES tags (id)  ON DELETE CASCADE,
    PRIMARY KEY (task_id, tag_id)
);

INSERT INTO tags (name, user_id) VALUES
    ('urgent',   1),   -- id 1, ada
    ('home',     1),   -- id 2, ada
    ('learning', 1),   -- id 3, ada
    ('someday',  1),   -- id 4, ada (not used on anything yet)
    ('garden',   2),   -- id 5, grace
    ('urgent',   2);   -- id 6, grace

INSERT INTO task_tags (task_id, tag_id) VALUES
    (1, 3),           -- Finish Module 2    -> learning
    (2, 3), (2, 1),   -- Learn Jinja        -> learning, urgent
    (3, 3),           -- Try Bootstrap      -> learning
    (4, 2), (4, 1),   -- Buy gifts          -> home, urgent
    (5, 2),           -- Book travel        -> home
    (7, 5), (7, 6),   -- Order seeds        -> garden, urgent
    (8, 5),           -- Build planter      -> garden
    (9, 5);           -- Buy gloves         -> garden

-- check queries
SELECT COUNT(*) FROM task_tags;   -- 11
SELECT COUNT(*) FROM tags;        -- 6

SELECT g.name
FROM task_tags AS tt
JOIN tags  AS g ON tt.tag_id  = g.id
JOIN tasks AS t ON tt.task_id = t.id
WHERE t.title = 'Learn Jinja'
ORDER BY g.name;

SELECT t.title
FROM tasks AS t
JOIN task_tags AS tt ON tt.task_id = t.id
JOIN tags      AS g  ON g.id = tt.tag_id
WHERE g.name = 'urgent'
ORDER BY t.title;

SELECT t.title
FROM tasks AS t
JOIN task_tags AS tt ON tt.task_id = t.id
JOIN tags      AS g  ON g.id = tt.tag_id
JOIN users     AS u  ON u.id = g.user_id
WHERE g.name = 'urgent'
  AND u.username = 'ada'
ORDER BY t.title;

SELECT t.title
FROM tasks AS t
LEFT JOIN task_tags AS tt ON tt.task_id = t.id
WHERE tt.tag_id IS NULL;

SELECT u.username, g.name, COUNT(tt.task_id) AS n
FROM tags AS g
JOIN users AS u ON u.id = g.user_id
LEFT JOIN task_tags AS tt ON tt.tag_id = g.id
GROUP BY g.id, u.username, g.name
ORDER BY n DESC, u.username, g.name;

SELECT t.title, group_concat(g.name, ', ') AS tags
FROM tasks AS t
LEFT JOIN task_tags AS tt ON tt.task_id = t.id
LEFT JOIN tags      AS g  ON g.id = tt.tag_id
GROUP BY t.id, t.title
ORDER BY t.id;

BEGIN;
DELETE FROM tasks WHERE id = 2;
SELECT COUNT(*) FROM task_tags;   -- 9, down from 11
ROLLBACK;

BEGIN;
DELETE FROM tags WHERE id = 3;
SELECT COUNT(*) FROM task_tags;   -- 8, down from 11
ROLLBACK;

SELECT COUNT(*) FROM task_tags;   -- 11 again

EXPLAIN QUERY PLAN
SELECT * FROM tasks WHERE project_id = 2;

CREATE INDEX idx_tasks_project_id ON tasks (project_id);

EXPLAIN QUERY PLAN
SELECT * FROM tasks WHERE project_id = 2;

EXPLAIN QUERY PLAN SELECT * FROM task_tags WHERE task_id = 3;
EXPLAIN QUERY PLAN SELECT * FROM task_tags WHERE tag_id = 3;

CREATE INDEX idx_task_tags_tag_id ON task_tags (tag_id);
EXPLAIN QUERY PLAN SELECT * FROM task_tags WHERE tag_id = 3;

-- get all tags for a user

SELECT g.name
FROM tags AS g
JOIN users AS u ON u.id = g.user_id
WHERE u.username = 'ada'
ORDER BY g.name;

-- get all tasks and projects for a project that has a specific tag
SELECT t.title, p.name AS project
FROM tasks AS t
JOIN projects  AS p  ON t.project_id = p.id
JOIN task_tags AS tt ON tt.task_id = t.id
JOIN tags      AS g  ON g.id = tt.tag_id
WHERE g.name = 'home'
ORDER BY t.title;

-- -get task title(s) for specific tasks
SELECT t.title
FROM tasks AS t
JOIN task_tags AS tt ON tt.task_id = t.id
JOIN tags      AS g  ON g.id = tt.tag_id
WHERE g.user_id = 1
  AND g.name IN ('urgent', 'learning')
GROUP BY t.id, t.title
HAVING COUNT(*) = 2;

-- get task titles and counts for all tasks
SELECT t.title, COUNT(tt.tag_id) AS tag_count
FROM tasks AS t
LEFT JOIN task_tags AS tt ON tt.task_id = t.id
GROUP BY t.id, t.title
ORDER BY t.id;

-- get projects for a specific user that has no tasks
SELECT g.name
FROM tags AS g
LEFT JOIN task_tags AS tt ON tt.tag_id = g.id
WHERE g.user_id = 1
  AND tt.task_id IS NULL;

-- insert data and verify
INSERT INTO task_tags (task_id, tag_id) VALUES (3, 2);

SELECT g.name
FROM task_tags AS tt
JOIN tags AS g ON g.id = tt.tag_id
WHERE tt.task_id = 3
ORDER BY g.name;
