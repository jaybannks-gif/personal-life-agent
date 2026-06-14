"""Email tool — reads the user's two Gmail accounts (personal + work)."""

from config import settings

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
    """Fetch a short summary of recent emails from one or both Gmail accounts."""
    account = tool_input.get("account") or "both"
    unread_only = bool(tool_input.get("unread_only", False))
    max_results = int(tool_input.get("max_results") or 10)
    max_results = max(1, min(max_results, 25))  # keep requests sensible

    accounts = settings.GMAIL_ACCOUNTS if account == "both" else [account]
    # Summarise each requested inbox and stack the sections together.
    return "\n\n".join(
        _summarise_inbox(acct, unread_only, max_results) for acct in accounts
    )


def _summarise_inbox(account: str, unread_only: bool, max_results: int) -> str:
    """Read one inbox and return a compact, human-readable summary.

    Returns a friendly message (rather than raising) for the common setup
    snags — libraries not installed, or the account not connected yet — so a
    single problem never crashes the whole briefing.
    """
    # Imported here (not at the top of the file) so the rest of the agent still
    # runs even before the Google libraries are installed.
    try:
        from googleapiclient.discovery import build

        from tools.google_auth import load_credentials
    except ImportError:
        return (
            f"[{account}] Google libraries aren't installed yet. "
            f"Run: pip install -r requirements.txt"
        )

    creds = load_credentials(account, settings.GMAIL_SCOPES)
    if creds is None:
        return (
            f"[{account}] inbox isn't connected yet. "
            f"Run: python -m tools.google_auth {account}"
        )

    try:
        service = build("gmail", "v1", credentials=creds, cache_discovery=False)

        # Gmail search query. "in:inbox" stays out of spam/archive; add the
        # unread filter only when asked.
        query = "in:inbox"
        if unread_only:
            query += " is:unread"

        # Step 1: get the list of matching message IDs.
        listing = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
        message_refs = listing.get("messages", [])
        if not message_refs:
            kind = "unread " if unread_only else ""
            return f"[{account}] No {kind}messages in the inbox."

        # Step 2: fetch just the headers + preview snippet for each message.
        lines = [f"[{account}] {len(message_refs)} message(s):"]
        for ref in message_refs:
            msg = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=ref["id"],
                    format="metadata",
                    metadataHeaders=["From", "Subject", "Date"],
                )
                .execute()
            )
            headers = {
                h["name"]: h["value"]
                for h in msg.get("payload", {}).get("headers", [])
            }
            lines.append(
                f"- From: {headers.get('From', '(unknown)')}\n"
                f"  Subject: {headers.get('Subject', '(no subject)')}\n"
                f"  When: {headers.get('Date', '')}\n"
                f"  Preview: {msg.get('snippet', '')}"
            )
        return "\n".join(lines)
    except Exception as exc:  # surface the problem instead of crashing the briefing
        return f"[{account}] Couldn't read Gmail: {exc}"


if __name__ == "__main__":
    # Quick manual test that doesn't involve the AI at all:
    #   python -m tools.gmail_tool
    print(execute({"account": "both", "unread_only": False, "max_results": 5}))
