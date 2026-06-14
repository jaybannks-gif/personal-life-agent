"""Weather tool — London forecast."""

TOOL_SCHEMA = {
    "name": "get_weather",
    "description": (
        "Get the London weather forecast. Use it for the day ahead in the "
        "morning, a quick conditions update at midday, or tomorrow's outlook in "
        "the evening wrap-up."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "day": {
                "type": "string",
                "enum": ["today", "tomorrow"],
                "description": "Which day to forecast. Defaults to today.",
            },
        },
        "required": [],
    },
}


def execute(tool_input: dict) -> str:
    """STUB — not yet wired to a weather API.

    TODO (next phase):
      - Call a weather API for London (e.g. the keyless Open-Meteo, or
        OpenWeatherMap with an API key).
      - Return a short forecast: conditions, high/low temperature, chance of
        rain, and anything notable (wind, warnings) for the requested day.
    """
    return "[STUB] get_weather is not implemented yet — no weather data available."
