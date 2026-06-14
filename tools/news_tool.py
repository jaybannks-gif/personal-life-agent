"""News tool — current headlines."""

TOOL_SCHEMA = {
    "name": "get_news",
    "description": (
        "Fetch current news headlines. Used mainly in the morning briefing to "
        "give a quick read on what's happening in the world and the UK."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": ["top", "world", "uk", "business", "technology", "science"],
                "description": "Headline category. Defaults to top.",
            },
            "count": {
                "type": "integer",
                "description": "How many headlines to return (e.g. 5).",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to a news API.

    TODO (next phase):
      - Call a news source (e.g. NewsAPI.org, the Guardian API, or an RSS feed).
      - Filter by the requested category and limit to `count` items.
      - Return each headline with its source and a one-line summary.
    """
    return "[STUB] get_news is not implemented yet — no news data available."
