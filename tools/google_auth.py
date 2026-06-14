"""
Shared Google sign-in helper.

Gmail uses it now; Calendar and Tasks will reuse it later — they all log in to
the same Google account the same way.

How Google sign-in works here, in plain terms:
  1. You download ONE "client secrets" file from Google once (credentials.json).
  2. The first time you connect an account, a browser opens; you log in and
     approve read-only access. We save the resulting permission slip ("token")
     to a file for that account.
  3. After that, the agent reuses — and silently refreshes — that saved token,
     so it never needs the browser again. That's what lets it run unattended.

Two entry points, kept deliberately separate:
  - load_credentials()  : run time. Reuses/refreshes a saved token. NEVER opens
                          a browser, so it's safe for the scheduled briefings.
  - authorize()         : one-time setup. Opens a browser to connect an account.
"""

import os

from config import settings


def _token_path(account: str) -> str:
    """Where this account's saved login token lives (one file per account)."""
    return os.path.join(settings.GOOGLE_TOKEN_DIR, f"token_{account}.json")


def _save(creds, token_file: str) -> None:
    with open(token_file, "w", encoding="utf-8") as fh:
        fh.write(creds.to_json())


def load_credentials(account: str, scopes: list[str]):
    """Load a saved Google login for one account, refreshing it silently if it
    has expired. Returns None if the account has never been connected.

    This NEVER opens a browser, so it is safe to call from an unattended run.
    To connect an account for the first time, use the command-line helper at the
    bottom of this file.
    """
    # Imported inside the function so simply importing this module doesn't
    # require the Google libraries to be installed.
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    token_file = _token_path(account)
    if not os.path.exists(token_file):
        return None  # never connected

    creds = Credentials.from_authorized_user_file(token_file, scopes)
    if creds.valid:
        return creds
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())  # silent renewal — no browser
        _save(creds, token_file)
        return creds
    return None  # token exists but can't be used — reconnect the account


def authorize(account: str, scopes: list[str]):
    """One-time interactive login for an account. Opens a browser, then saves the
    token so future runs don't need the browser again."""
    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(
        settings.GOOGLE_CLIENT_SECRETS, scopes
    )
    creds = flow.run_local_server(port=0)
    _save(creds, _token_path(account))
    return creds


def _main() -> None:
    """Command-line helper to connect an account:

        python -m tools.google_auth personal
        python -m tools.google_auth work
    """
    import sys

    if len(sys.argv) != 2:
        raise SystemExit(
            "Usage: python -m tools.google_auth <account-label>   "
            "(e.g. 'personal' or 'work')"
        )
    account = sys.argv[1]
    authorize(account, settings.GMAIL_SCOPES)
    print(f"Connected '{account}'. Saved token to {_token_path(account)}")


if __name__ == "__main__":
    _main()
