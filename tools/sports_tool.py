"""Sports tool — results and fixtures for the user's interests."""

TOOL_SCHEMA = {
    "name": "get_sports",
    "description": (
        "Get recent results and upcoming fixtures for the user's sporting "
        "interests. Use it for last night's results in the morning and for "
        "this evening's fixtures later in the day."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "sport": {
                "type": "string",
                "description": "Which sport to cover, e.g. football, F1, tennis.",
            },
            "team": {
                "type": "string",
                "description": "Optional specific team or competitor to focus on.",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to a sports API.

    TODO (next phase):
      - Call a sports-data API (e.g. TheSportsDB, API-Football).
      - Pull recent results and upcoming fixtures for the user's teams/sports
        (the followed teams should become a config setting).
      - Return each result/fixture with the competition, opponents, score or
        kickoff time.
    """
    return "[STUB] get_sports is not implemented yet — no sports data available."
