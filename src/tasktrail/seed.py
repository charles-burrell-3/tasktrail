from datetime import date
from sqlalchemy import delete
from .models import Project, Tag, Task, db
from .sample_data import PROJECTS

# Which tags each sample task gets, by title.
TAGS_BY_TASK = {
    "Finish Module 2": ["learning"],
    "Learn Jinja": ["learning", "urgent"],
    "Try Bootstrap": ["learning"],
    "Buy gifts": ["home", "urgent"],
    "Book travel": ["home"],
}


def seed():
    """Throw away the database, and fill it with the sample data."""
    db.session.execute(delete(Project))  # the database cascades to tasks and links
    db.session.execute(delete(Tag))

    # "someday" isn't used by any task, which is useful for testing.
    tags = {name: Tag(name=name) for name in ("urgent", "home", "learning", "someday")}
    db.session.add_all(tags.values())

    for item in PROJECTS:
        project = Project(
            name=item["name"],
            description=item["description"],
            tasks=[
                Task(
                    title=t["title"],
                    status=t["status"],
                    priority=t["priority"],
                    due_date=date.fromisoformat(t["due"]) if t.get("due") else None,
                    tags=[tags[name] for name in TAGS_BY_TASK.get(t["title"], [])],
                )
                for t in item["tasks"]
            ],
        )
        db.session.add(project)

    db.session.commit()