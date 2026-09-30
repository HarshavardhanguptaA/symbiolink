"""
SymbioLink — Firestore Seed Script for Materials Collection
======================================================
Uses Firestore REST API directly with the OAuth2 token stored by
firebase-tools. No service account key required.

USAGE
-----
    python seed_materials.py
"""

import json
import logging
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

# ── Config ──────────────────────────────────────────────────────────────────
PROJECT_ID = "symbiolink-ef050"
COLLECTION = "materials"
BASE_URL = (
    f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}"
    f"/databases/(default)/documents/{COLLECTION}"
)

SEEDED_AT = datetime.now(timezone.utc).isoformat()


# ── Token management ─────────────────────────────────────────────────────────
FIREBASE_CLI_CLIENT_ID = (
    "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
)
FIREBASE_CLI_CLIENT_SECRET = "j9iVZfS8ySqWFynDEGduoaoT"


def load_token() -> str:
    """Load and if necessary refresh the OAuth2 access token from firebase-tools."""
    cfg_path = Path.home() / ".config" / "configstore" / "firebase-tools.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"firebase-tools config not found at {cfg_path}. "
            "Run: npx firebase-tools login"
        )
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    tokens = cfg.get("tokens", {})

    access_token = tokens.get("access_token", "")
    refresh_token = tokens.get("refresh_token", "")
    expires_at = tokens.get("expires_at", 0)

    if not access_token or time.time() > (expires_at / 1000) - 60:
        log.info("Access token expired or missing — refreshing...")
        access_token = _refresh_token(refresh_token, cfg_path, cfg)

    log.info("Token loaded.")
    return access_token


def _refresh_token(refresh_token: str, cfg_path: Path, cfg: dict) -> str:
    """Use the refresh token to get a new access token and save it."""
    payload = urllib.parse.urlencode({
        "client_id": FIREBASE_CLI_CLIENT_ID,
        "client_secret": FIREBASE_CLI_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }).encode()

    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=payload,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read())

    new_token = result["access_token"]
    cfg["tokens"]["access_token"] = new_token
    cfg["tokens"]["expires_at"] = int(time.time() * 1000) + int(result.get("expires_in", 3600)) * 1000
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    log.info("Token refreshed and saved.")
    return new_token


# ── REST API helpers ──────────────────────────────────────────────────────────

def _make_request(method: str, url: str, token: str, body: dict = None) -> tuple[int, dict]:
    """Make an authenticated Firestore REST API request."""
    data = json.dumps(body).encode() if body else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def document_exists(doc_id: str, token: str) -> bool:
    """Return True if the Firestore document exists."""
    url = f"{BASE_URL}/{doc_id}"
    status, _ = _make_request("GET", url, token)
    return status == 200


def create_document(doc_id: str, data: dict, token: str) -> bool:
    """
    Write a Firestore document ONLY if it does not already exist.
    """
    if document_exists(doc_id, token):
        log.warning("SKIP — document already exists: %s/%s", COLLECTION, doc_id)
        return False

    url = f"{BASE_URL}/{doc_id}"
    body = {"fields": {k: to_firestore(v) for k, v in data.items()}}
    status, resp = _make_request("PATCH", url, token, body)

    if status in (200, 201):
        log.info("CREATED — %s/%s", COLLECTION, doc_id)
        return True
    else:
        log.error("FAILED to create %s/%s — HTTP %s: %s", COLLECTION, doc_id, status, resp)
        return None


# ── Firestore value serialiser ────────────────────────────────────────────────

def to_firestore(value) -> dict:
    """Recursively convert a Python value to Firestore REST API format."""
    if value is None:
        return {"nullValue": None}
    if isinstance(value, bool):
        return {"booleanValue": value}
    if isinstance(value, int):
        return {"integerValue": str(value)}
    if isinstance(value, float):
        return {"doubleValue": value}
    if isinstance(value, str):
        return {"stringValue": value}
    if isinstance(value, list):
        return {"arrayValue": {"values": [to_firestore(v) for v in value]}}
    if isinstance(value, dict):
        return {"mapValue": {"fields": {k: to_firestore(v) for k, v in value.items()}}}
    return {"stringValue": str(value)}


# ── Document definitions ──────────────────────────────────────────────────────

# Authoritative source: Handbook of Polymers (2nd Edition)
AUTHORITATIVE_SOURCE_TITLE = "Handbook of Polymers (2nd Edition)"
AUTHORITATIVE_SOURCE_QUALITY = "peer_reviewed_handbook"

DOCUMENTS = {
    "pp": {
        "material_id": "pp",
        "name": "Polypropylene",
        "family": "Polyolefins",
        "density": {"min": 0.895, "max": 0.92, "unit": "g/cm³"},
        "melting_range": {"min": 160, "max": 170, "unit": "°C"},
        "tensile_strength": {"min": 27, "max": 41, "unit": "MPa"},
        "melt_flow_information": "Highly dependent on grade (typically 0.5 to 100+ g/10min).",
        "thermal_properties": "Semi-crystalline, glass transition Tg ~ -20 to 0 °C.",
        "common_processes": ["Injection Molding", "Extrusion", "Blow Molding", "Thermoforming"],
        "common_applications": ["Packaging", "Automotive parts", "Textiles", "Consumer goods"],
        "recycling_notes": "Recycles well mechanically; retains tensile strength but may lose impact resistance.",
        "compatibility_notes": "Generally incompatible with other polymers like PE or PET without compatibilizers.",
        "source_title": AUTHORITATIVE_SOURCE_TITLE,
        "source_url": None,
        "doi": None,
        "source_quality": AUTHORITATIVE_SOURCE_QUALITY,
        "validation_required": True,
        "seeded_at": SEEDED_AT,
    },
    "hdpe": {
        "material_id": "hdpe",
        "name": "High-Density Polyethylene",
        "family": "Polyolefins",
        "density": {"min": 0.94, "max": 0.97, "unit": "g/cm³"},
        "melting_range": {"min": 120, "max": 135, "unit": "°C"},
        "tensile_strength": {"min": 20, "max": 30, "unit": "MPa"},
        "melt_flow_information": "Varies by grade.",
        "thermal_properties": "Semi-crystalline, Tg ~ -120 °C.",
        "common_processes": ["Blow Molding", "Injection Molding", "Extrusion"],
        "common_applications": ["Bottles", "Pipes", "Toys", "Packaging"],
        "recycling_notes": "Highly recyclable, widely collected. Regrind often used in pipes and non-food packaging.",
        "compatibility_notes": "Not easily blended with other plastics without compatibilizers; mixing with PP reduces properties.",
        "source_title": AUTHORITATIVE_SOURCE_TITLE,
        "source_url": None,
        "doi": None,
        "source_quality": AUTHORITATIVE_SOURCE_QUALITY,
        "validation_required": True,
        "seeded_at": SEEDED_AT,
    },
    "ldpe": {
        "material_id": "ldpe",
        "name": "Low-Density Polyethylene",
        "family": "Polyolefins",
        "density": {"min": 0.91, "max": 0.94, "unit": "g/cm³"},
        "melting_range": {"min": 105, "max": 115, "unit": "°C"},
        "tensile_strength": {"min": 8, "max": 20, "unit": "MPa"},
        "melt_flow_information": "Varies by grade, good flow properties for films.",
        "thermal_properties": "Semi-crystalline with branching, Tg ~ -120 °C.",
        "common_processes": ["Film Blowing", "Extrusion", "Injection Molding"],
        "common_applications": ["Plastic bags", "Films", "Squeezable bottles"],
        "recycling_notes": "Recyclable into refuse bags and agricultural films. Degradation of optical properties occurs.",
        "compatibility_notes": "Compatible with LLDPE; generally incompatible with polar polymers.",
        "source_title": AUTHORITATIVE_SOURCE_TITLE,
        "source_url": None,
        "doi": None,
        "source_quality": AUTHORITATIVE_SOURCE_QUALITY,
        "validation_required": True,
        "seeded_at": SEEDED_AT,
    },
    "abs": {
        "material_id": "abs",
        "name": "Acrylonitrile Butadiene Styrene",
        "family": "Styrenics",
        "density": {"min": 1.04, "max": 1.07, "unit": "g/cm³"},
        "melting_range": {"min": None, "max": None, "unit": None, "note": "Amorphous; softens over a range (Tg ~105°C)."},
        "tensile_strength": {"min": 35, "max": 50, "unit": "MPa"},
        "melt_flow_information": "Requires pre-drying as it is hygroscopic.",
        "thermal_properties": "Amorphous polymer, good impact resistance at low temperatures.",
        "common_processes": ["Injection Molding", "Extrusion (Sheet)"],
        "common_applications": ["Electronic housings", "Automotive interior parts", "Toys"],
        "recycling_notes": "Can be mechanically recycled but may suffer yellowing and loss of impact strength over multiple cycles.",
        "compatibility_notes": "Often blended with PC (PC/ABS blend).",
        "source_title": AUTHORITATIVE_SOURCE_TITLE,
        "source_url": None,
        "doi": None,
        "source_quality": AUTHORITATIVE_SOURCE_QUALITY,
        "validation_required": True,
        "seeded_at": SEEDED_AT,
    },
    "pvc": {
        "material_id": "pvc",
        "name": "Polyvinyl Chloride",
        "family": "Vinyls",
        "density": {"min": 1.30, "max": 1.45, "unit": "g/cm³"},
        "melting_range": {"min": None, "max": None, "unit": None, "note": "Amorphous; decomposes before melting if unstabilized."},
        "tensile_strength": {"min": 40, "max": 60, "unit": "MPa", "note": "For rigid PVC (uPVC). Flexible PVC is much lower."},
        "melt_flow_information": "Thermally sensitive; requires stabilizers during processing.",
        "thermal_properties": "Amorphous, Tg ~ 82 °C. Decomposes at high temperatures releasing HCl.",
        "common_processes": ["Extrusion", "Injection Molding", "Calendering"],
        "common_applications": ["Pipes", "Window profiles", "Cables (flexible)", "Flooring"],
        "recycling_notes": "Requires careful separation. Halogenated, so processing must avoid degradation which releases toxic HCl.",
        "compatibility_notes": "Incompatible with most other plastics, highly sensitive to contamination.",
        "source_title": AUTHORITATIVE_SOURCE_TITLE,
        "source_url": None,
        "doi": None,
        "source_quality": AUTHORITATIVE_SOURCE_QUALITY,
        "validation_required": True,
        "seeded_at": SEEDED_AT,
    },
}


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    log.info("=" * 65)
    log.info("SymbioLink — Firestore seed: materials")
    log.info("=" * 65)

    try:
        token = load_token()
    except Exception as e:
        log.error("Failed to load authentication token: %s", e)
        sys.exit(1)

    results = {}
    for doc_id, data in DOCUMENTS.items():
        results[doc_id] = create_document(doc_id, data, token)

    log.info("=" * 65)
    log.info("Seed complete. Summary:")
    for doc_id, outcome in results.items():
        if outcome is True:
            label = "CREATED ✓"
        elif outcome is False:
            label = "SKIPPED (already exists)"
        else:
            label = "FAILED ✗"
        log.info("  %-20s %s", doc_id, label)

if __name__ == "__main__":
    main()
