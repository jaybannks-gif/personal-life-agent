"""
Central configuration for the Personal Life Agent.

Everything in this file is *non-secret*. Real secrets (your Claude API key,
Google OAuth tokens, etc.) live in a `.env` file that is git-ignored and loaded
at runtime — they are never hard-coded here. See `.env.example`.
"""

import os
from zoneinfo import ZoneInfo

# --- Where the user lives -----------------------------------------------------
# Used by the weather / local-events tools and to work out "what time is it"
# for the schedule below. ZoneInfo handles the GMT <-> BST switch automatically.
TIMEZONE = ZoneInfo("Europe/London")
LOCATION = "London, UK"

# --- Which Claude model powers the agent --------------------------------------
# Opus 4.8 is a highly capable model, well-suited to the multi-step
# "gather from many sources, then synthesise one briefing" job this agent does.
MODEL = "claude-opus-4-8"

# Upper bound on tokens for the agent's responses. 16k is ample for a daily
# briefing and keeps us comfortably inside the SDK's non-streaming timeout.
MAX_TOKENS = 16_000

# --- Safety rail on the agentic loop ------------------------------------------
# The ReAct loop keeps calling tools until Claude decides it's done. This caps
# the number of round-trips so a bug (e.g. a tool that always errors) can never
# spin forever or run up an unexpected bill.
MAX_AGENT_ITERATIONS = 10

# --- Accounts we pull from ----------------------------------------------------
# Just *labels* here. Each label gets its own saved Google login (token file),
# so the two inboxes stay separate. See tools/google_auth.py.
GMAIL_ACCOUNTS = ["personal", "work"]

# --- Google sign-in (Gmail now; Calendar + Tasks reuse this later) ------------
# One OAuth "client secrets" file, downloaded once from Google Cloud Console.
GOOGLE_CLIENT_SECRETS = os.environ.get("GOOGLE_CLIENT_SECRETS", "credentials.json")
# Folder where each account's saved login token is cached (one file per account:
# token_personal.json, token_work.json). Kept out of git by .gitignore.
GOOGLE_TOKEN_DIR = os.environ.get("GOOGLE_TOKEN_DIR", ".")
# Read-only access — the agent only ever *reads* mail, never sends or deletes.
GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# --- Daily schedule (UK time) -------------------------------------------------
# Documentation for you + whatever scheduler you use (cron, systemd timer, a
# cloud scheduler, etc.). The agent itself derives the current mode from the
# clock at runtime — see config/briefing_modes.py.
SCHEDULE = {
    "morning": "07:00",
    "midday": "13:00",
    "evening": "18:00",
}

# --- Secrets (read from the environment, never committed) ---------------------
# The Anthropic SDK reads ANTHROPIC_API_KEY from the environment on its own; we
# also read it here purely so we can show a friendly error if it's missing.
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
