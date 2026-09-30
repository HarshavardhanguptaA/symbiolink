"""
SymbioLink — Firestore Materials Audit & Migration Script
======================================================
Audits existing materials documents to strictly conform to the required schema,
migrates old field names (e.g. 'family' -> 'polymer_family'), and creates
missing materials (lldpe, pet).

It overwrites documents fully so no stray/legacy fields remain.
"""

import json
import logging
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

PROJECT_ID = "symbiolink-ef050"
COLLECTION = "materials"
BASE_URL = (
    f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}"
    f"/databases/(default)/documents/{COLLECTION}"
)

# ── Token management ─────────────────────────────────────────────────────────
FIREBASE_CLI_CLIENT_ID = "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
FIREBASE_CLI_CLIENT_SECRET = "j9iVZfS8ySqWFynDEGduoaoT"

def load_token() -> str:
    cfg_path = Path.home() / ".config" / "configstore" / "firebase-tools.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    tokens = cfg.get("tokens", {})
    at = tokens.get("access_token", "")
    exp = tokens.get("expires_at", 0)
    if not at or time.time() > (exp / 1000) - 60:
        payload = urllib.parse.urlencode({
            "client_id": FIREBASE_CLI_CLIENT_ID,
            "client_secret": FIREBASE_CLI_CLIENT_SECRET,
            "grant_type": "refresh_token",
            "refresh_token": tokens["refresh_token"],
        }).encode()
        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token", data=payload, method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            at = json.loads(resp.read())["access_token"]
    return at

# ── REST API helpers ──────────────────────────────────────────────────────────

def _make_request(method: str, url: str, token: str, body: dict = None) -> tuple[int, dict]:
    data = json.dumps(body).encode() if body else None
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read()
            return resp.status, json.loads(content) if content else {}
    except urllib.error.HTTPError as e:
        content = e.read()
        return e.code, json.loads(content) if content else {}

def from_firestore(fv):
    if "stringValue" in fv: return fv["stringValue"]
    if "integerValue" in fv: return int(fv["integerValue"])
    if "doubleValue" in fv: return float(fv["doubleValue"])
    if "booleanValue" in fv: return fv["booleanValue"]
    if "nullValue" in fv: return None
    if "arrayValue" in fv: return [from_firestore(v) for v in fv["arrayValue"].get("values", [])]
    if "mapValue" in fv: return {k: from_firestore(v) for k, v in fv["mapValue"].get("fields", {}).items()}
    return str(fv)

def to_firestore(value):
    if value is None: return {"nullValue": None}
    if isinstance(value, bool): return {"booleanValue": value}
    if isinstance(value, int): return {"integerValue": str(value)}
    if isinstance(value, float): return {"doubleValue": value}
    if isinstance(value, str): return {"stringValue": value}
    if isinstance(value, list): return {"arrayValue": {"values": [to_firestore(v) for v in value]}}
    if isinstance(value, dict): return {"mapValue": {"fields": {k: to_firestore(v) for k, v in value.items()}}}
    return {"stringValue": str(value)}

def get_document(doc_id: str, token: str) -> dict:
    url = f"{BASE_URL}/{doc_id}"
    status, resp = _make_request("GET", url, token)
    if status == 200:
        return {k: from_firestore(v) for k, v in resp.get("fields", {}).items()}
    return None

def delete_document(doc_id: str, token: str) -> bool:
    url = f"{BASE_URL}/{doc_id}"
    status, _ = _make_request("DELETE", url, token)
    return status in (200, 204)

def set_document(doc_id: str, data: dict, token: str) -> bool:
    url = f"{BASE_URL}/{doc_id}"
    body = {"fields": {k: to_firestore(v) for k, v in data.items()}}
    status, resp = _make_request("PATCH", url, token, body)
    return status in (200, 201)

# ── Data processing ───────────────────────────────────────────────────────────

REQUIRED_FIELDS = [
    "material_id", "name", "polymer_family", "density", "melting_range",
    "tensile_strength", "thermal_properties", "common_manufacturing_processes",
    "common_applications", "recycling_notes", "compatibility_notes",
    "source_title", "source_url", "doi", "source_quality",
    "evidence_notes", "validation_required"
]

SOURCE_BOOK = "Handbook of Polymers (2nd Edition), George Wypych, ChemTec Publishing, 2016"

# For brand new materials
NEW_MATERIALS = {
    "lldpe": {
        "material_id": "lldpe",
        "name": "Linear Low-Density Polyethylene",
        "polymer_family": "Polyolefins",
        "density": {"min": 0.91, "max": 0.94, "unit": "g/cm³"},
        "melting_range": {"min": 120, "max": 130, "unit": "°C"},
        "tensile_strength": {"min": 15, "max": 30, "unit": "MPa"},
        "thermal_properties": "Semi-crystalline, Tg ~ -120 °C.",
        "common_manufacturing_processes": ["Film Blowing", "Extrusion", "Injection Molding"],
        "common_applications": ["Stretch film", "Agricultural film", "Flexible packaging"],
        "recycling_notes": "Recyclable via mechanical processes, often blended with LDPE.",
        "compatibility_notes": "Compatible with LDPE and HDPE. Requires compatibilizers for polar polymers.",
        "source_title": SOURCE_BOOK,
        "source_url": None,
        "doi": None,
        "source_quality": "peer_reviewed_handbook",
        "evidence_notes": "Properties are highly grade-dependent (e.g. co-monomer type and content). Generic ranges from Handbook of Polymers.",
        "validation_required": True,
    },
    "pet": {
        "material_id": "pet",
        "name": "Polyethylene Terephthalate",
        "polymer_family": "Polyesters",
        "density": {"min": 1.38, "max": 1.45, "unit": "g/cm³"},
        "melting_range": {"min": 250, "max": 260, "unit": "°C"},
        "tensile_strength": {"min": 50, "max": 70, "unit": "MPa"},
        "thermal_properties": "Semi-crystalline to amorphous depending on thermal history, Tg ~ 70 °C.",
        "common_manufacturing_processes": ["Stretch Blow Molding", "Injection Molding", "Extrusion (Fibers/Sheet)"],
        "common_applications": ["Beverage bottles", "Textile fibers", "Thermoformed packaging"],
        "recycling_notes": "Highly recyclable via mechanical or chemical depolymerization (rPET). Must be rigorously dried before processing.",
        "compatibility_notes": "Incompatible with PVC (PVC contamination degrades PET severely).",
        "source_title": SOURCE_BOOK,
        "source_url": None,
        "doi": None,
        "source_quality": "peer_reviewed_handbook",
        "evidence_notes": "Properties depend strongly on crystallinity and orientation. Generic ranges from Handbook of Polymers.",
        "validation_required": True,
    }
}

def migrate_and_audit():
    token = load_token()
    materials = ["pp", "hdpe", "ldpe", "lldpe", "abs", "pet", "pvc"]

    for mat_id in materials:
        log.info("Processing %s...", mat_id)
        
        # Read existing or use new
        existing = get_document(mat_id, token)
        
        if existing:
            log.info("Migrating existing document: %s", mat_id)
            new_data = {f: None for f in REQUIRED_FIELDS}
            new_data["material_id"] = existing.get("material_id") or mat_id
            new_data["name"] = existing.get("name")
            new_data["polymer_family"] = existing.get("family") or existing.get("polymer_family")
            new_data["density"] = existing.get("density")
            new_data["melting_range"] = existing.get("melting_range")
            new_data["tensile_strength"] = existing.get("tensile_strength")
            new_data["thermal_properties"] = existing.get("thermal_properties")
            new_data["common_manufacturing_processes"] = existing.get("common_processes") or existing.get("common_manufacturing_processes")
            new_data["common_applications"] = existing.get("common_applications")
            new_data["recycling_notes"] = existing.get("recycling_notes")
            new_data["compatibility_notes"] = existing.get("compatibility_notes")
            
            # Correct source title
            st = existing.get("source_title")
            if st and "Handbook of Polymers" in st:
                new_data["source_title"] = SOURCE_BOOK
            else:
                new_data["source_title"] = st
            
            new_data["source_url"] = existing.get("source_url")
            new_data["doi"] = existing.get("doi")
            new_data["source_quality"] = existing.get("source_quality")
            new_data["validation_required"] = existing.get("validation_required", True)
            
            # Combine melt flow info into evidence notes if present
            ev_notes = "Properties are highly grade-dependent. Generic ranges extracted from Handbook of Polymers."
            if existing.get("melt_flow_information"):
                ev_notes += f" Legacy melt_flow_information: {existing['melt_flow_information']}"
            new_data["evidence_notes"] = ev_notes

            # Recreate exactly
            delete_document(mat_id, token)
            set_document(mat_id, new_data, token)
            
        else:
            if mat_id in NEW_MATERIALS:
                log.info("Creating missing document: %s", mat_id)
                new_data = NEW_MATERIALS[mat_id]
                set_document(mat_id, new_data, token)
            else:
                log.error("Document %s missing and no definition provided!", mat_id)

    # Verification phase
    log.info("=" * 65)
    log.info("VERIFICATION REPORT")
    log.info("=" * 65)
    
    for mat_id in materials:
        doc = get_document(mat_id, token)
        if not doc:
            log.error("Failed to verify %s: document not found", mat_id)
            continue
            
        print(f"\n[{mat_id.upper()}]")
        actual_fields = set(doc.keys())
        expected_fields = set(REQUIRED_FIELDS)
        if actual_fields != expected_fields:
            log.warning("Schema mismatch for %s!", mat_id)
            log.warning("Missing: %s", expected_fields - actual_fields)
            log.warning("Extra: %s", actual_fields - expected_fields)
        else:
            print("Schema: PERFECT MATCH (exactly 17 fields)")
            
        for f in ["density", "melting_range", "tensile_strength"]:
            print(f"  {f}: {doc.get(f)}")
            
        print(f"  Source Title: {doc.get('source_title')}")
        print(f"  Source Quality: {doc.get('source_quality')}")
        print(f"  Evidence Notes: {doc.get('evidence_notes')}")
        
        nulls = [k for k, v in doc.items() if v is None]
        print(f"  Fields left null: {nulls}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    migrate_and_audit()
