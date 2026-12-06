from datetime import date

from sqlalchemy import delete

from .models import Project, Tag, Task, User, db
from .sample_data import PROJECTS

# Development accounts only. These passwords are public, so never use anything
# like them on a real site.
SAMPLE_USERS = [
    {"email": "ada@example.com", "username": "ada", "password": "ada-password-1"},
    {"email": "grace@example.com", "username": "grace", "password": "grace-password-1"},
]

# Which tags each of ada's sample tasks gets, by title.
TAGS_BY_TASK = {
    "Finish Module 2": ["learning"],
    "Learn Jinja": ["learning", "urgent"],
    "Try Bootstrap": ["learning"],
    "Buy gifts": ["home", "urgent"],
    "Book travel": ["home"],
}


def _make_user(email, username, password):
    user = User(email=email, username=username)
    user.set_password(password)
    return user


def seed():
    """Empty the tables, and fill them with sample users and data."""
    # Deleting users cascades, in the database, to their projects, tags and tasks.
    db.session.execute(delete(User))

    ada = _make_user(**SAMPLE_USERS[0])
    grace = _make_user(**SAMPLE_USERS[1])
    db.session.add_all([ada, grace])

    # Ada's tags. "someday" isn't used by any task, which is useful for testing.
    ada_tags = {
        name: Tag(name=name, user=ada)
        for name in ("urgent", "home", "learning", "someday")
    }

    for item in PROJECTS:
        db.session.add(
            Project(
                name=item["name"],
                description=item["description"],
                user=ada,
                tasks=[
                    Task(
                        title=t["title"],
                        status=t["status"],
                        priority=t["priority"],
                        due_date=date.fromisoformat(t["due"]) if t.get("due") else None,
                        tags=[ada_tags[n] for n in TAGS_BY_TASK.get(t["title"], [])],
                    )
                    for t in item["tasks"]
                ],
            )
        )

    # Grace has her own project and her own tags, with names that overlap
    # with Ada's ("urgent"). That's allowed, because tags belong to a user.
    grace_garden = Tag(name="garden", user=grace)
    grace_urgent = Tag(name="urgent", user=grace)
    db.session.add(
        Project(
            name="Garden",
            description="Spring planting",
            user=grace,
            tasks=[
                Task(title="Order seeds", priority=1, due_date=date(2026, 12, 5),
                     tags=[grace_garden, grace_urgent]),
                Task(title="Build planter", status="in_progress",
                     due_date=date(2026, 12, 12), tags=[grace_garden]),
                Task(title="Buy gloves", status="done", priority=3,
                     due_date=date(2026, 11, 20), tags=[grace_garden]),
            ],
        )
    )

    db.session.commit()
