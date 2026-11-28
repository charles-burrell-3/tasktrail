````
# TaskTrail database design

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
```
````
    PROJECTS {
        integer id PK
        text name
        integer user_id FK
    }
````
````