"""
SymbioLink — Firestore Transformation Pathways Patch Script
======================================================
1. Updates pathway_pet_mech_01 (No change to title due to verification failure).
2. Updates pathway_hdpe_recyc_01 with verified peer-reviewed source.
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
COLLECTION = "transformation_pathways"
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

def main():
    log.info("=" * 65)
    log.info("SymbioLink — Firestore Patch: transformation_pathways")
    log.info("=" * 65)

    try:
        token = load_token()
    except Exception as e:
        log.error("Failed to load token: %s", e)
        sys.exit(1)

    # 1. Update PET pathway
    pet_doc = get_document("pathway_pet_mech_01", token)
    if pet_doc:
        # Title metadata cannot be verified for the provided DOI (DOI points to Carbon Dots paper).
        # We leave source_title unchanged and note the limitation.
        pet_doc["evidence_notes"] = (
            "Literature confirms repeated thermo-mechanical cycling drops molecular weight/tensile properties. "
            "LIMITATION: Exact published title metadata for the provided DOI (10.3390/polymers16192801) could not be verified."
        )
        set_document("pathway_pet_mech_01", pet_doc, token)
        log.info("Patched pathway_pet_mech_01")

    # 2. Update HDPE pathway
    hdpe_doc = get_document("pathway_hdpe_recyc_01", token)
    if hdpe_doc:
        # We overwrite claims that were hallucinated, matching the new verified DOI
        hdpe_doc["source_title"] = "Blending Recycled High-Density Polyethylene HDPE (rHDPE) with Virgin (vHDPE) as an Effective Approach to Improve the Mechanical Properties"
        hdpe_doc["doi"] = "10.3390/recycling8010002"
        hdpe_doc["source_url"] = "https://doi.org/10.3390/recycling8010002"
        hdpe_doc["source_quality"] = "peer_reviewed_journal"
        
        # New verified claims
        hdpe_doc["input_waste"] = "Recycled HDPE (rHDPE)"
        hdpe_doc["transformation"] = "Melt blending with virgin HDPE (vHDPE)"
        hdpe_doc["output_material"] = "rHDPE/vHDPE blend"
        hdpe_doc["potential_applications"] = [] # Not explicitly verified from abstract
        hdpe_doc["property_changes"] = {
            "mechanical_properties": "improved compared to 100% rHDPE"
        }
        hdpe_doc["compatibility_requirements"] = ["Blend compatibility between rHDPE and vHDPE"]
        hdpe_doc["process_requirements"] = ["Melt blending"]
        hdpe_doc["constraints"] = ["Mechanical properties depend on the blend ratio of rHDPE to vHDPE"]
        
        hdpe_doc["evidence_notes"] = (
            "The verified source investigates blending rHDPE with vHDPE to improve mechanical properties. "
            "LIMITATION: Evidence is insufficient to explicitly distinguish post-industrial from post-consumer HDPE waste, "
            "and specific end-applications were not verified from the abstract. Unsupported previous claims removed."
        )
        
        set_document("pathway_hdpe_recyc_01", hdpe_doc, token)
        log.info("Patched pathway_hdpe_recyc_01")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
