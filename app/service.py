from __future__ import annotations


from datetime import datetime, timezone
from typing import Any

from .store import load_tasks, next_task_id, save_tasks


def list_tasks(
    status: str | None = None,
    q: str | None = None
) -> list[dict[str, Any]]:
    """Return task records, optionally filtered by status and search text."""

    tasks = load_tasks()
    filtered: list[dict[str, Any]] = []

    # Prepare search text once, outside the loop.
    search_term = q.casefold() if q else None

    for task in tasks:

        # Bug A Fix: Correct status filtering.
        if status is not None and task["status"] != status:
            continue

        # Feature C: Case-insensitive search in title and description.
        if search_term is not None:
            title = str(task.get("title", "")).casefold()
            description = str(task.get("description", "")).casefold()

            if (
                search_term not in title
                and search_term not in description
            ):
                continue

        filtered.append(task)

    return filtered


def get_task(task_id: int) -> dict[str, Any] | None:
    """Find a single task by ID."""

    tasks = load_tasks()

    return next(
        (task for task in tasks if task["id"] == task_id),
        None
    )


def create_task(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new task and persist it."""

    tasks = load_tasks()

    task = {
        "id": next_task_id(tasks),
        "title": payload["title"],
        "description": payload["description"],
        "status": "open",
        "priority": payload["priority"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
    }

    tasks.append(task)

    save_tasks(tasks)

    return task


def complete_task(task_id: int) -> dict[str, Any] | None:
    """Mark a task as completed and persist the changes."""

    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:

            # Bug B Fix: Update the original task.
            task["status"] = "done"

            task["completed_at"] = (
                datetime.now(timezone.utc).isoformat()
            )

            # Save the updated task list to JSON storage.
            save_tasks(tasks)

            return task

    return None
