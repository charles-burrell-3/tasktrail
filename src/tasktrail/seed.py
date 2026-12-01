from datetime import date

from .models import Project, Task, db
from .sample_data import PROJECTS


def seed():
    """Throw away the database, and fill it with the sample data."""
    db.drop_all()
    db.create_all()

    for item in PROJECTS:
        project = Project(name=item["name"], description=item["description"])
        db.session.add(project)
        db.session.flush()  # sends the INSERT, so project.id has a value

        for t in item["tasks"]:
            due = date.fromisoformat(t["due"]) if t.get("due") else None
            db.session.add(
                Task(
                    title=t["title"],
                    status=t["status"],
                    priority=t["priority"],
                    due_date=due,
                    project_id=project.id,
                )
            )

    db.session.commit()