"""Tasks / reminders tool — reads the user's to-do list."""

TOOL_SCHEMA = {
    "name": "get_tasks",
    "description": (
        "List the user's reminders and to-do tasks. Use this to surface what's "
        "due today, what's overdue, or what's still outstanding later in the day."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "filter": {
                "type": "string",
                "enum": ["due_today", "overdue", "outstanding", "all"],
                "description": "Which subset of tasks to return. Defaults to due_today.",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to a tasks/reminders backend.

    TODO (next phase):
      - Connect to the task source (e.g. Google Tasks, Apple Reminders export,
        or Todoist) — decide which during the integration phase.
      - Apply the requested filter (due today, overdue, outstanding, all).
      - Return each task with its title, due date/time, and completion state.
    """
    return "[STUB] get_tasks is not implemented yet — no task data available."
