"""Calendar tool — reads the user's Google Calendar."""

TOOL_SCHEMA = {
    "name": "get_calendar",
    "description": (
        "Read the user's Google Calendar events for a given window — today's full "
        "schedule in the morning, the next few hours at midday, or a preview of "
        "tomorrow in the evening."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "window": {
                "type": "string",
                "enum": ["today", "rest_of_day", "tomorrow", "next_24h"],
                "description": "Which time window to fetch events for.",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to Google Calendar.

    TODO (next phase):
      - Authenticate via the Google Calendar API (OAuth 2.0).
      - List events within the requested window.
      - Return each event with start/end time, title, location, and attendees.
    """
    return "[STUB] get_calendar is not implemented yet — no calendar data available."
