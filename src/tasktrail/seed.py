from datetime import date

from .models import Project, Task, db
from .sample_data import PROJECTS


def seed():
    """Throw away the database, and fill it with the sample data."""
    db.drop_all()
    db.create_all()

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
                )
                for t in item["tasks"]
            ],
        )
        db.session.add(project)

    db.session.commit()