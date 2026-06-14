#!/usr/bin/env python3
"""
Personal Life Agent — main entry point.

This is the "brain stem" of the project. It:
  1. works out *which* briefing to run from the clock (7am / 1pm / 6pm),
  2. builds the instructions (system prompt) for that run,
  3. runs the ReAct loop that lets Claude pull from your tools and then write
     the briefing, and
  4. delivers the result.

Run it:
    python agent.py                 # auto-detect the mode from the current UK time
    python agent.py --mode morning  # force a specific mode (handy for testing)

NOTE: every tool is currently a stub, so the loop runs end-to-end but the data
is placeholder text. Wiring the tools to real APIs is the next phase.
"""

import argparse
from datetime import datetime

import anthropic
from dotenv import load_dotenv

from config import settings
from config.briefing_modes import MODES, BriefingMode, mode_for_hour
from tools.registry import ALL_TOOLS, dispatch

# Load secrets from a local `.env` file into the environment, so that the
# Anthropic client (and, later, the tools) can read their keys. No-op if the
# variables are already set another way.
load_dotenv()


# --------------------------------------------------------------------------- #
# 1. Decide which briefing to run                                             #
# --------------------------------------------------------------------------- #
def choose_mode(override: str | None) -> BriefingMode:
    """Pick the briefing mode — either forced via --mode, or from the clock."""
    if override:
        return MODES[override]
    now = datetime.now(settings.TIMEZONE)
    return mode_for_hour(now.hour)


# --------------------------------------------------------------------------- #
# 2. Build the system prompt for this run                                     #
# --------------------------------------------------------------------------- #
def build_system_prompt(mode: BriefingMode) -> str:
    """Turn a BriefingMode into the instructions Claude will follow.

    The system prompt is stable *per mode* — it doesn't change from request to
    request within a run — which keeps behaviour predictable (and makes prompt
    caching easy to add later).
    """
    return (
        "You are a personal life-orchestration assistant. Your job is to gather "
        "information using the tools available to you and then write a single, "
        "clear, skimmable briefing for your user.\n\n"
        f"This is the {mode.title} ({settings.SCHEDULE.get(mode.key, '')} UK time). "
        f"{mode.purpose}\n\n"
        f"What this run should cover:\n{mode.focus}\n\n"
        "Guidelines:\n"
        "- Use the tools to fetch real information before writing. Don't guess or "
        "invent data.\n"
        "- If a tool fails or returns nothing, say so briefly and carry on.\n"
        "- Group the briefing into clear sections with short, scannable bullets.\n"
        "- Lead with anything urgent or time-sensitive.\n"
        f"- The user is based in {settings.LOCATION}."
    )


# --------------------------------------------------------------------------- #
# 3. The ReAct loop: reason -> act (tools) -> observe -> repeat               #
# --------------------------------------------------------------------------- #
def run_briefing(mode: BriefingMode) -> str:
    """Run the agentic loop for one briefing and return the final text.

    "ReAct" = Reason + Act. On each turn Claude either:
      - asks to call one or more tools  (stop_reason == "tool_use"), or
      - decides it has enough and writes the briefing (stop_reason == "end_turn").
    We keep looping until it's done — or until we hit the safety cap.
    """
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

    system_prompt = build_system_prompt(mode)

    # The kick-off message. Everything after this is Claude reasoning and the
    # back-and-forth of tool calls + results.
    messages = [
        {"role": "user", "content": f"Please prepare my {mode.title.lower()}."}
    ]

    for _ in range(settings.MAX_AGENT_ITERATIONS):
        # --- REASON: ask the model what to do next ------------------------- #
        response = client.messages.create(
            model=settings.MODEL,
            max_tokens=settings.MAX_TOKENS,
            system=system_prompt,
            tools=ALL_TOOLS,
            # Adaptive thinking lets Claude decide how much to "think" between
            # tool calls — a good fit for the plan / gather / synthesise shape
            # of this job.
            thinking={"type": "adaptive"},
            messages=messages,
        )

        # If Claude is finished reasoning, it stops with "end_turn" and the
        # final briefing is in the text blocks of this response.
        if response.stop_reason == "end_turn":
            return _extract_text(response)

        # Otherwise Claude wants to use one or more tools. Record its turn
        # verbatim (including any thinking + tool_use blocks) before we reply —
        # the API needs the full turn echoed back.
        messages.append({"role": "assistant", "content": response.content})

        # --- ACT + OBSERVE: run each requested tool, collect the results --- #
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  -> calling tool: {block.name}({block.input})")
                result = dispatch(block.name, block.input)          # ACT
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,  # must match the tool_use id
                        "content": result,        # OBSERVE
                    }
                )

        # Feed the observations back so Claude can reason about them next turn.
        messages.append({"role": "user", "content": tool_results})

    # If we fall out of the loop, Claude kept asking for tools past the cap.
    return (
        "[The agent reached its iteration limit before finishing. Increase "
        "MAX_AGENT_ITERATIONS in config/settings.py, or check for a tool that "
        "keeps failing.]"
    )


def _extract_text(response) -> str:
    """Pull the plain-text blocks out of a final response and join them."""
    return "\n".join(block.text for block in response.content if block.type == "text")


# --------------------------------------------------------------------------- #
# 4. Deliver the briefing                                                     #
# --------------------------------------------------------------------------- #
def deliver(briefing: str, mode: BriefingMode) -> None:
    """Send the finished briefing to the user.

    For now we just print it to the terminal. Keeping delivery in one small
    function means that later — when it becomes a push notification, an email,
    or a Telegram message — there's a single place to change.
    """
    print("\n" + "=" * 60)
    print(mode.title)
    print("=" * 60)
    print(briefing)
    # TODO (next phase): push notification / email / messaging integration.


# --------------------------------------------------------------------------- #
# 5. Entry point                                                              #
# --------------------------------------------------------------------------- #
def main() -> None:
    parser = argparse.ArgumentParser(description="Run a personal life briefing.")
    parser.add_argument(
        "--mode",
        choices=list(MODES),
        help="Force a briefing mode instead of detecting it from the clock.",
    )
    args = parser.parse_args()

    if not settings.ANTHROPIC_API_KEY:
        raise SystemExit(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your "
            "key (or export it in your shell), then run again."
        )

    mode = choose_mode(args.mode)
    print(f"Running '{mode.key}' briefing...")
    briefing = run_briefing(mode)
    deliver(briefing, mode)


if __name__ == "__main__":
    main()
