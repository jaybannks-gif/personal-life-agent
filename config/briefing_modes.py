"""
The three "moods" of the day.

The agent runs three times daily and should behave differently each time.
Rather than scatter `if mode == "morning"` checks all over the code, we describe
each mode *once*, here, as data:

    - key       : internal id ("morning" | "midday" | "evening")
    - title     : the human label shown at the top of the briefing
    - purpose   : a one-line summary of what this run is for
    - focus     : the detailed instruction we feed to Claude
    - emphasise : which tools matter most for this run (a hint, not a hard limit)

`agent.py` looks up the right mode from the current UK time and turns it into the
system prompt for that run.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class BriefingMode:
    key: str
    title: str
    purpose: str
    focus: str
    emphasise: list[str] = field(default_factory=list)


# 7am — the big one. Set the user up for the whole day.
MORNING = BriefingMode(
    key="morning",
    title="Morning Briefing",
    purpose="The full picture to start the day.",
    focus=(
        "Give a complete briefing for the day ahead. Cover: anything important "
        "that arrived overnight in either inbox, the full calendar for today, "
        "tasks and reminders due today, the London weather for the day, the top "
        "news headlines, any relevant sport, and notable local events. Lead with "
        "whatever needs attention first."
    ),
    emphasise=[
        "get_emails", "get_calendar", "get_tasks", "get_weather",
        "get_news", "get_sports", "get_local_events",
    ],
)

# 1pm — a light touch. What changed, what's next.
MIDDAY = BriefingMode(
    key="midday",
    title="Midday Check-in",
    purpose="A light touch: what changed and what's next.",
    focus=(
        "Give a short check-in for the afternoon. Focus on what has changed "
        "since the morning: new or urgent emails, the next few calendar items, "
        "tasks still outstanding, and any weather change worth knowing. Keep it "
        "brief — this is a nudge, not a full report."
    ),
    emphasise=["get_emails", "get_calendar", "get_tasks"],
)

# 6pm — wind down today, prep tomorrow.
EVENING = BriefingMode(
    key="evening",
    title="Evening Wrap-up",
    purpose="Close out today and get a head start on tomorrow.",
    focus=(
        "Wrap up the day and prepare for tomorrow. Cover: emails still needing a "
        "reply, what's left undone on today's task list, a preview of tomorrow's "
        "calendar, tomorrow's London weather, and any evening or upcoming local "
        "events. End on what to prepare tonight for a smooth tomorrow."
    ),
    emphasise=["get_emails", "get_calendar", "get_tasks", "get_weather", "get_local_events"],
)

# Look modes up by id, e.g. MODES["morning"].
MODES = {m.key: m for m in (MORNING, MIDDAY, EVENING)}


def mode_for_hour(hour: int) -> BriefingMode:
    """Map an hour (0-23, UK time) to the briefing mode for that run.

    We use *ranges* rather than exact times so the agent still does the sensible
    thing if the scheduler fires a little early or late — or if you run it by
    hand at, say, 9am to test the morning briefing.
    """
    if hour < 11:
        return MORNING
    if hour < 16:
        return MIDDAY
    return EVENING
