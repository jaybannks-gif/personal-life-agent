"""Tool modules for the Personal Life Agent.

Each module in this package defines one capability the agent can use. The
contract is deliberately tiny so the modules are easy to read and easy to add:

    TOOL_SCHEMA : dict   # what Claude sees — name, description, input schema
    execute(input)       # what actually runs when Claude calls the tool

`tools/registry.py` collects every module's schema and handler and wires them
into the agent. Right now every execute() is a stub returning placeholder text —
the real API calls come in the next phase.
"""
