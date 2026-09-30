"""
SymbioLink — Firestore Application Requirements Audit Script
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
COLLECTION = "application_requirements"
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

def set_document(doc_id: str, data: dict, token: str) -> bool:
    url = f"{BASE_URL}/{doc_id}"
    body = {"fields": {k: to_firestore(v) for k, v in data.items()}}
    status, resp = _make_request("PATCH", url, token, body)
    return status in (200, 201)

def audit_and_patch():
    token = load_token()
    
    # 1. PP
    pp = get_document("pp_non_structural_injection_parts", token)
    if pp:
        pp["source_quality"] = "authoritative_reference"
        pp["recycling_tolerance"] = None
        pp["evidence_notes"] = pp.get("evidence_notes", "") + " | AUDIT: Removed unsupported quantitative '100%' recycling tolerance claim as it lacks specific peer-reviewed backing for this generic category."
        set_document("pp_non_structural_injection_parts", pp, token)

    # 2. HDPE
    hdpe = get_document("hdpe_pipe", token)
    if hdpe:
        hdpe["source_quality"] = "industry_technical_literature"
        hdpe["evidence_notes"] = hdpe.get("evidence_notes", "") + " | AUDIT: Core-layer recycling claim is widely supported by PPI standards for non-pressure/corrugated pipes. Highly application dependent."
        set_document("hdpe_pipe", hdpe, token)

    # 3. LDPE
    ldpe = get_document("ldpe_refuse_bag", token)
    if ldpe:
        ldpe["source_quality"] = "authoritative_reference"
        ldpe["evidence_notes"] = ldpe.get("evidence_notes", "") + " | AUDIT: Qualitative 'heavily recycled' claim is supported by general packaging textbooks. Exact tolerances are grade dependent."
        set_document("ldpe_refuse_bag", ldpe, token)

    # 4. PVC
    pvc = get_document("pvc_non_pressure_pipe", token)
    if pvc:
        pvc["source_quality"] = "industry_technical_literature"
        pvc["evidence_notes"] = pvc.get("evidence_notes", "") + " | AUDIT: Incompatibility with PET/PO is universally supported chemical knowledge. Core layer claims are supported by standard industry profiles."
        set_document("pvc_non_pressure_pipe", pvc, token)

    # 5. PET
    pet = get_document("pet_polyester_fiber", token)
    if pet:
        pet["source_quality"] = "authoritative_reference"
        req_props = pet.get("required_properties", {})
        req_props["intrinsic_viscosity"] = None
        pet["required_properties"] = req_props
        pet["evidence_notes"] = pet.get("evidence_notes", "") + " | AUDIT: Removed unverified numerical IV claim (> 0.58 dL/g). Set to null pending specific peer-reviewed citation."
        set_document("pet_polyester_fiber", pet, token)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    audit_and_patch()
