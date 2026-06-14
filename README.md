# Personal Life Agent

A personal life-orchestration agent that runs **three times a day** and delivers
a single, skimmable briefing pulled from everything going on in your life —
email, calendar, tasks, weather, news, sport, and what's on locally.

It's built on the **Claude API with tool use**: Claude is given a set of tools
(get your email, read your calendar, check the weather…), decides which ones to
call, gathers what it needs, and then writes the briefing.

> **Status: skeleton.** The structure, the agent loop, and the time-based logic
> are all here and runnable, but every tool is a **stub** returning placeholder
> text. Wiring the tools to real APIs is the next phase.

---

## What it does

Three runs a day, each with a different job (all times **UK / Europe-London**,
so they follow GMT/BST automatically):

| Time  | Mode                | What it's for                                                            |
|-------|---------------------|--------------------------------------------------------------------------|
| 07:00 | **Morning Briefing**| The full picture: overnight email, today's calendar, tasks due, weather, news, sport, local events. |
| 13:00 | **Midday Check-in** | A light touch: what changed since morning — new/urgent email, the next few calendar items, outstanding tasks. |
| 18:00 | **Evening Wrap-up** | Close out today + prep tomorrow: emails still needing replies, undone tasks, tomorrow's calendar & weather, evening/upcoming events. |

### Where the information comes from

- **2 Gmail accounts** (personal + work)
- **Google Calendar**
- **Reminders / tasks**
- **London weather**
- **News** headlines
- **Sport** (results + fixtures)
- **Local events** in London

Each of these is a **tool** the agent can call. Today they're stubs; each one
becomes a real API integration in the next phase.

---

## How it works (the short version)

The core is a **ReAct loop** ("Reason + Act") in `agent.py`:

```
        ┌─────────────────────────────────────────────┐
        │  What time is it? -> pick the briefing mode  │   (7am / 1pm / 6pm)
        └───────────────────────┬─────────────────────┘
                                │
                                ▼
        ┌─────────────────────────────────────────────┐
        │  Build the system prompt for that mode       │
        └───────────────────────┬─────────────────────┘
                                │
                                ▼
        ┌─────────────────────────────────────────────┐
        │  LOOP:                                       │
        │   1. Ask Claude what to do      (REASON)     │
        │   2. Claude asks for a tool?                 │
        │        -> run it                (ACT)        │
        │        -> give back the result  (OBSERVE)    │
        │   3. Repeat until Claude writes the briefing │
        └───────────────────────┬─────────────────────┘
                                │
                                ▼
        ┌─────────────────────────────────────────────┐
        │  Deliver the briefing                        │   (prints for now)
        └─────────────────────────────────────────────┘
```

Claude drives the loop: it decides *which* tools to call and *when* it has
enough information to stop and write. The Python code's job is just to run the
tools Claude asks for and hand back the results.

---

## Project structure

```
personal-life-agent/
├── agent.py               # Entry point: time logic + the ReAct loop + delivery
├── requirements.txt       # Python dependencies
├── .env.example           # Template for secrets — copy to .env (which is git-ignored)
├── .gitignore             # Keeps secrets (.env, tokens, keys) out of git
│
├── config/                # Non-secret settings, in one place
│   ├── settings.py        # Model, location, timezone, schedule, safety limits
│   └── briefing_modes.py  # The 7am / 1pm / 6pm modes, described as data
│
└── tools/                 # One module per capability (all stubs for now)
    ├── registry.py        # Collects every tool + dispatches calls from Claude
    ├── gmail_tool.py      # get_emails       — 2 Gmail accounts
    ├── calendar_tool.py   # get_calendar     — Google Calendar
    ├── tasks_tool.py      # get_tasks        — reminders / to-dos
    ├── weather_tool.py    # get_weather      — London forecast
    ├── news_tool.py       # get_news         — headlines
    ├── sports_tool.py     # get_sports       — results + fixtures
    └── events_tool.py     # get_local_events — what's on in London
```

---

## Getting started

**1. Requirements:** Python 3.10+

**2. Install dependencies** (a virtual environment is recommended):

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**3. Add your Claude API key:**

```bash
cp .env.example .env
# then edit .env and set ANTHROPIC_API_KEY=sk-ant-...
```

**4. Run it:**

```bash
python agent.py                  # auto-detect the mode from the current UK time
python agent.py --mode morning   # force a mode (morning | midday | evening) to test
```

Most tools are still stubs, so the briefing will note those sources aren't
available yet — but **Gmail is real** once you connect it (below), and either
way you'll see the **whole loop work**: Claude reasoning, calling tools, and
assembling a briefing.

### Connect your Gmail accounts (one-time)

The email tool reads your two inboxes with **read-only** access (it can never
send or delete). To set it up:

1. In the [Google Cloud Console](https://console.cloud.google.com/), create a
   project, enable the **Gmail API**, and create an **OAuth client ID** of type
   *Desktop app*. Download its JSON and save it as `credentials.json` in the
   project root.
2. Connect each account — a browser window opens for you to log in and approve:

   ```bash
   python -m tools.google_auth personal
   python -m tools.google_auth work
   ```

   This saves `token_personal.json` and `token_work.json`. Those files and
   `credentials.json` are git-ignored, so they're never committed.
3. Test the email tool on its own, without involving the AI:

   ```bash
   python -m tools.gmail_tool
   ```

   You should see a few recent messages from each inbox.

---

## Roadmap

- [x] Project structure, config, and the three briefing modes
- [x] The ReAct agent loop + time-based mode selection
- [x] Tool stubs (schemas defined, handlers return placeholders)
- [x] Real integration: **Gmail ×2** (read-only) — see "Connect your Gmail accounts"
- [ ] Real integrations: Calendar, tasks, weather, news, sport, events
- [ ] Real delivery (push notification / email / messaging)
- [ ] Scheduling (cron / cloud scheduler to fire at 07:00, 13:00, 18:00)
```
