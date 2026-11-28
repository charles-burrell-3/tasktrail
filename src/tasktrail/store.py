from .sample_data import PROJECTS


def _next_id(items):
    """Return one more than the biggest id in items (or 1 if it's empty)."""
    return max((item["id"] for item in items), default=0) + 1


def _due_text(due):
    """Turn a date (or None) into the text we store."""
    return due.isoformat() if due else ""


def add_project(name, description):
    project = {
        "id": _next_id(PROJECTS),
        "name": name,
        "description": description,
        "tasks": [],
    }
    PROJECTS.append(project)
    return project


def update_project(project, name, description):
    project["name"] = name
    project["description"] = description


def delete_project(project):
    PROJECTS.remove(project)


def find_task(project, task_id):
    """Find a task inside this project, or return None."""
    for task in project["tasks"]:
        if task["id"] == task_id:
            return task
    return None


def add_task(project, title, status, priority, due):
    all_tasks = [task for p in PROJECTS for task in p["tasks"]]
    task = {
        "id": _next_id(all_tasks),
        "title": title,
        "status": status,
        "priority": priority,
        "due": _due_text(due),
    }
    project["tasks"].append(task)
    return task


def update_task(task, title, status, priority, due):
    task["title"] = title
    task["status"] = status
    task["priority"] = priority
    task["due"] = _due_text(due)


def delete_task(project, task):
    project["tasks"].remove(task)