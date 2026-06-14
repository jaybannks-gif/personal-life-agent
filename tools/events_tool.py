"""Local-events tool — what's on in London."""

TOOL_SCHEMA = {
    "name": "get_local_events",
    "description": (
        "Find notable events happening in London. Use it to highlight things on "
        "today (morning) or coming up this evening and tomorrow (evening wrap-up)."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "when": {
                "type": "string",
                "enum": ["today", "tonight", "this_week"],
                "description": "The time window to search for events. Defaults to today.",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to an events API.

    TODO (next phase):
      - Call a local-events source (e.g. Ticketmaster Discovery, Eventbrite, or
        a London listings feed) scoped to the user's area.
      - Filter to the requested window (today, tonight, this week).
      - Return each event with its name, venue, and start time.
    """
    return "[STUB] get_local_events is not implemented yet — no events data available."
