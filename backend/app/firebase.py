"""
SymbioLink — Firebase Admin SDK connection module.

Rules:
- Initializes once (singleton pattern).
- Reads existing documents safely.
- Write helper guards against accidental overwrite of existing documents.
- Never silently overwrites an existing Firestore record.
"""
import json
import logging
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1 import DocumentSnapshot
from google.oauth2.credentials import Credentials as OAuth2Credentials

from app.config import settings

logger = logging.getLogger(__name__)

_db: Any = None  # Firestore client singleton

# Firebase CLI OAuth client (public, used by firebase-tools itself)
_CLI_CLIENT_ID = "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
_CLI_CLIENT_SECRET = "j9iVZfS8ySqWFynDEGduoaoT"


def _load_firebase_cli_credential():
    """
    Build an OAuth2 credential from the refresh token stored by
    ``npx firebase-tools login``.  This is a DEVELOPMENT-ONLY fallback;
    production should use a service account key or ADC.
    """
    cfg_path = Path.home() / ".config" / "configstore" / "firebase-tools.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"Firebase CLI config not found at {cfg_path}. "
            "Run: npx firebase-tools login"
        )
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    tokens = cfg.get("tokens", {})
    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        raise ValueError("No refresh_token in firebase-tools config.")

    cred_dict = {
        "type": "authorized_user",
        "client_id": _CLI_CLIENT_ID,
        "client_secret": _CLI_CLIENT_SECRET,
        "refresh_token": refresh_token,
    }
    return credentials.RefreshToken(cred_dict)


def _init_firebase() -> None:
    """Initialize Firebase Admin SDK exactly once."""
    if firebase_admin._apps:
        return

    svc_path = Path(settings.firebase_service_account_path)

    if svc_path.exists():
        logger.info("Initialising Firebase with service account: %s", svc_path)
        cred = credentials.Certificate(str(svc_path))
        firebase_admin.initialize_app(cred)
        return

    # Try Application Default Credentials first
    try:
        import google.auth
        google.auth.default()
        logger.info("Initialising Firebase with Application Default Credentials.")
        cred = credentials.ApplicationDefault()
        firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id})
        return
    except Exception:
        pass

    # Fall back to Firebase CLI token (development only)
    logger.warning(
        "No service account or ADC found. "
        "Falling back to Firebase CLI token (development only)."
    )
    try:
        refresh_cred = _load_firebase_cli_credential()
        app_options = {"projectId": settings.firebase_project_id}
        firebase_admin.initialize_app(refresh_cred, app_options)
    except Exception as exc:
        raise RuntimeError(
            "Could not initialise Firebase. Provide a service account key, "
            "set up ADC, or run 'npx firebase-tools login'."
        ) from exc


def get_db():
    """Return the Firestore client, initialising Firebase if needed."""
    global _db
    if _db is None:
        _init_firebase()
        _db = firestore.client()
        logger.info("Firestore client initialised for project: %s", settings.firebase_project_id)
    return _db


# ---------------------------------------------------------------------------
# Safe read helpers
# ---------------------------------------------------------------------------

def read_document(collection: str, document_id: str) -> dict | None:
    """
    Read a single Firestore document.
    Returns the document data dict or None if the document does not exist.
    """
    db = get_db()
    ref = db.collection(collection).document(document_id)
    snap: DocumentSnapshot = ref.get()
    if snap.exists:
        return snap.to_dict()
    return None


def read_collection(collection: str) -> list[dict]:
    """
    Read all documents in a collection.
    Returns a list of dicts with an added '_id' field.
    """
    db = get_db()
    docs = db.collection(collection).stream()
    results = []
    for doc in docs:
        data = doc.to_dict()
        data["_id"] = doc.id
        results.append(data)
    return results


# ---------------------------------------------------------------------------
# Safe write helpers
# ---------------------------------------------------------------------------

def safe_create_document(collection: str, document_id: str, data: dict) -> str:
    """
    Create a new Firestore document ONLY if it does not already exist.
    Raises ValueError if the document already exists.
    Returns the document ID on success.
    """
    db = get_db()
    ref = db.collection(collection).document(document_id)
    snap = ref.get()
    if snap.exists:
        raise ValueError(
            f"Document '{collection}/{document_id}' already exists. "
            "Use update_document() to modify existing records."
        )
    ref.set(data)
    logger.info("Created document: %s/%s", collection, document_id)
    return document_id


def create_document_auto_id(collection: str, data: dict) -> str:
    """
    Create a new Firestore document with an auto-generated ID.
    Safe — never touches existing documents.
    Returns the new document ID.
    """
    db = get_db()
    _, ref = db.collection(collection).add(data)
    logger.info("Created document with auto-id: %s/%s", collection, ref.id)
    return ref.id


def update_document(collection: str, document_id: str, data: dict) -> None:
    """
    Update specific fields on an existing document (merge = True).
    Does NOT overwrite the entire document — only provided fields are changed.
    Raises ValueError if the document does not exist.
    """
    db = get_db()
    ref = db.collection(collection).document(document_id)
    snap = ref.get()
    if not snap.exists:
        raise ValueError(
            f"Document '{collection}/{document_id}' does not exist. "
            "Use safe_create_document() to create new records."
        )
    ref.set(data, merge=True)
    logger.info("Updated document: %s/%s", collection, document_id)


def verify_existing_collections() -> dict:
    """
    Read-only verification that the known seed collections and documents exist.
    Returns a status report dict without modifying any data.
    """
    expected = {
        "indian_plastic_waste": ["cpcb_2021_22", "karnataka", "telangana", "tamil_nadu"],
        "plastic_process_knowledge": ["injection_molding", "extrusion"],
    }
    report = {}
    for collection, doc_ids in expected.items():
        report[collection] = {}
        for doc_id in doc_ids:
            data = read_document(collection, doc_id)
            report[collection][doc_id] = {
                "exists": data is not None,
                "fields": list(data.keys()) if data else [],
            }
    return report
