"""
The tool registry — the single place that knows about every tool.

The agent needs two things from this module:

  1. ALL_TOOLS   — the list of tool *schemas* we hand to the Claude API so the
                   model knows what it's allowed to call.
  2. dispatch()  — given a tool name + input chosen by Claude, run the matching
                   handler and return its result as text.

Adding a capability later is a three-step change: write a new
`tools/<thing>_tool.py` module (with a TOOL_SCHEMA and an execute()), import it
here, and add it to `_TOOL_MODULES`. Everything else updates automatically.
"""

from tools import (
    gmail_tool,
    calendar_tool,
    tasks_tool,
    weather_tool,
    news_tool,
    sports_tool,
    events_tool,
)

# Every tool module the agent is allowed to use. Add new modules to this list.
_TOOL_MODULES = [
    gmail_tool,
    calendar_tool,
    tasks_tool,
    weather_tool,
    news_tool,
    sports_tool,
    events_tool,
]

# 1. The schemas we send to the API (what Claude "sees").
ALL_TOOLS = [mod.TOOL_SCHEMA for mod in _TOOL_MODULES]

# 2. A name -> handler map, used to execute whatever Claude decides to call.
_HANDLERS = {mod.TOOL_SCHEMA["name"]: mod.execute for mod in _TOOL_MODULES}


def dispatch(tool_name: str, tool_input: dict) -> str:
    """Run one tool call and return its result as a string.

    Wrapped in try/except so that a single misbehaving tool never crashes the
    whole briefing — Claude simply receives the error text as the tool result
    and can note it or work around it.
    """
    handler = _HANDLERS.get(tool_name)
    if handler is None:
        return f"[ERROR] Unknown tool: {tool_name!r}"
    try:
        return handler(tool_input)
    except Exception as exc:  # surface *any* failure to Claude rather than crash
        return f"[ERROR] {tool_name} failed: {exc}"
