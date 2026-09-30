"""
SymbioLink — Firebase credential helper for the seed script.

Uses the access_token stored by firebase-tools CLI login so the seed script
can run without a separate service account JSON file.

This is a DEVELOPMENT ONLY helper. In production, use a service account key.
"""
import json
import logging
from pathlib import Path

import google.auth.credentials
import google.oauth2.credentials
from google.auth.transport.requests import Request as GoogleAuthRequest

log = logging.getLogger(__name__)


def load_firebase_tools_credentials():
    """
    Load the OAuth2 credentials stored by firebase-tools after `firebase login`.
    Returns a google.oauth2.credentials.Credentials object.
    """
    cfg_path = Path.home() / ".config" / "configstore" / "firebase-tools.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"firebase-tools config not found at {cfg_path}. "
            "Run `npx firebase-tools login` first."
        )

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    tokens = cfg.get("tokens", {})

    if not tokens.get("refresh_token"):
        raise ValueError(
            "No refresh_token found in firebase-tools config. "
            "Please run `npx firebase-tools login` again."
        )

    creds = google.oauth2.credentials.Credentials(
        token=tokens.get("access_token"),
        refresh_token=tokens["refresh_token"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id="563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com",
        client_secret="j9iVZfS8ySqWFynDEGduoaoT",
        scopes=[
            "https://www.googleapis.com/auth/cloud-platform",
            "https://www.googleapis.com/auth/firebase",
        ],
    )

    # Refresh if expired
    if not creds.valid:
        log.info("Refreshing Firebase credentials...")
        creds.refresh(GoogleAuthRequest())
        log.info("Credentials refreshed successfully.")

    return creds
