# TaskTrail database design

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
    USERS ||--o{ TAGS : owns
    PROJECTS ||--o{ TASKS : contains
    TASKS ||--o{ TASK_TAGS : has
    TAGS ||--o{ TASK_TAGS : labels

    USERS {
        integer id PK
        text email UK
        text username
        text password_hash
        text created_at
    }
    PROJECTS {
        integer id PK
        text name
        text description
        text created_at
        integer user_id FK
    }
    TASKS {
        integer id PK
        text title
        text notes
        text status
        integer priority
        text due_date
        text created_at
        text completed_at
        integer project_id FK
    }
    TAGS {
        integer id PK
        text name
        integer user_id FK
    }
    TASK_TAGS {
        integer task_id PK, FK
        integer tag_id PK, FK
    }
```