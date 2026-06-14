"""Email tool — reads the user's two Gmail accounts (personal + work)."""

# The schema Claude sees. The NAME and DESCRIPTION do a lot of work: Claude reads
# them to decide whether and how to call this tool, so they're written to be
# precise about *when* it's useful.
TOOL_SCHEMA = {
    "name": "get_emails",
    "description": (
        "Fetch recent emails from the user's Gmail accounts. Use this to surface "
        "unread or important messages — overnight mail in the morning, or "
        "anything urgent that has arrived since the last briefing. Can target one "
        "account or both."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "account": {
                "type": "string",
                "enum": ["personal", "work", "both"],
                "description": "Which inbox to read. Defaults to both.",
            },
            "unread_only": {
                "type": "boolean",
                "description": "If true, only return unread messages.",
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of emails to return (e.g. 10).",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to Gmail.

    TODO (next phase):
      - Authenticate to both Gmail accounts via the Gmail API (OAuth 2.0).
      - List messages matching the requested filters (unread, recency, account).
      - Return a compact summary per message: sender, subject, snippet, time,
        and which account it came from.
    """
    # A clearly-marked placeholder so the whole agent loop runs end-to-end today.
    return "[STUB] get_emails is not implemented yet — no email data available."
