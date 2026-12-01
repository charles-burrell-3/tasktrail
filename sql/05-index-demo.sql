-- Optional: see an index make a real difference.
-- Uses a separate, throwaway database so practice.db stays small.

.open big.db
.timer on

DROP TABLE IF EXISTS big_tasks;
CREATE TABLE big_tasks (
    id         INTEGER PRIMARY KEY,
    title      TEXT NOT NULL,
    project_id INTEGER NOT NULL
);

-- Make 500,000 rows. The recursive query counts from 1 to 500000.
WITH RECURSIVE n(i) AS (
    SELECT 1
    UNION ALL
    SELECT i + 1 FROM n WHERE i < 500000
)
INSERT INTO big_tasks (title, project_id)
SELECT 'Bulk task ' || i, 1 + (i % 1000)
FROM n;

-- Without an index: the database reads every row.
SELECT COUNT(*) FROM big_tasks WHERE project_id = 500;

CREATE INDEX idx_big_project ON big_tasks (project_id);

-- With an index: the database jumps straight there.
SELECT COUNT(*) FROM big_tasks WHERE project_id = 500;