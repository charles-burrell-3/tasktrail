from .sample_data import PROJECTS


def _next_id(items):
    """Return one more than the biggest id in items (or 1 if it's empty)."""
    return max((item["id"] for item in items), default=0) + 1


def add_project(name, description):
    project = {
        "id": _next_id(PROJECTS),
        "name": name,
        "description": description,
        "tasks": [],
    }
    PROJECTS.append(project)
    return project


def add_task(project, title, status, priority, due):
    all_tasks = [task for p in PROJECTS for task in p["tasks"]]
    task = {
        "id": _next_id(all_tasks),
        "title": title,
        "status": status,
        "priority": priority,
        "due": due.isoformat() if due else "",
    }
    project["tasks"].append(task)
    return task