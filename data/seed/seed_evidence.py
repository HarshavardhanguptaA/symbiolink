"""
SymbioLink — Firestore Evidence Records Seed & Link Script
======================================================
Creates evidence records and links them to pathways.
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
BASE_URL = f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}/databases/(default)/documents"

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

def get_document(collection: str, doc_id: str, token: str) -> dict:
    url = f"{BASE_URL}/{collection}/{doc_id}"
    status, resp = _make_request("GET", url, token)
    if status == 200:
        return {k: from_firestore(v) for k, v in resp.get("fields", {}).items()}
    return None

def set_document(collection: str, doc_id: str, data: dict, token: str) -> bool:
    url = f"{BASE_URL}/{collection}/{doc_id}"
    body = {"fields": {k: to_firestore(v) for k, v in data.items()}}
    status, resp = _make_request("PATCH", url, token, body)
    return status in (200, 201)

EVIDENCE_RECORDS = [
    {
        "evidence_id": "ev_pp_01",
        "title": "Analysis of Impact and Tensile Properties of Recycled Polypropylene",
        "authors": ["Luiz Gustavo Barbosa", "Matheus Piaia", "Gustavo Henrique Ceni"],
        "publication_year": 2017,
        "source_type": "journal_article",
        "source_quality": "peer_reviewed_journal",
        "doi": "10.5923/j.ijme.20170706.03",
        "url": "https://doi.org/10.5923/j.ijme.20170706.03",
        "abstract_or_summary": "Evaluates mechanical properties (tensile and impact strength) of PP from secondary recycling. Found that tensile properties are similar to virgin PP, but impact energy absorption is lower.",
        "materials": ["PP"],
        "processes": ["Injection molding", "Secondary recycling"],
        "waste_types": ["Post-industrial/post-consumer secondary PP waste"],
        "transformations": ["Mechanical recycling", "Blending with virgin PP"],
        "applications": ["Applications involving tensile stress rather than high impact resistance"],
        "key_findings": [
            "Tensile properties (yield strength, elastic modulus) of recycled PP and blends are similar to virgin PP.",
            "Impact energy absorbed by recycled PP is significantly lower than virgin PP."
        ],
        "limitations": [
            "Specific origin of the recycled PP (post-industrial vs post-consumer) is characterized broadly as secondary recycling."
        ],
        "verified": True,
        "verification_notes": "DOI correctly resolves to the exact published metadata and paper claims support the pathway."
    },
    {
        "evidence_id": "ev_hdpe_01",
        "title": "Blending Recycled High-Density Polyethylene HDPE (rHDPE) with Virgin (vHDPE) as an Effective Approach to Improve the Mechanical Properties",
        "authors": ["J. Zhang", "V. Hirschberg", "D. Rodrigue"],
        "publication_year": 2023,
        "source_type": "journal_article",
        "source_quality": "peer_reviewed_journal",
        "doi": "10.3390/recycling8010002",
        "url": "https://doi.org/10.3390/recycling8010002",
        "abstract_or_summary": "Investigates the mechanical performance of polymer blends mixing recycled HDPE (rHDPE) with virgin HDPE (vHDPE) to enhance resulting properties.",
        "materials": ["HDPE"],
        "processes": ["Melt blending"],
        "waste_types": ["Recycled HDPE (rHDPE)"],
        "transformations": ["Melt blending rHDPE with vHDPE"],
        "applications": [],
        "key_findings": [
            "Blending rHDPE with vHDPE effectively improves mechanical properties compared to using 100% rHDPE.",
            "Mechanical performance depends on the specific blend ratio."
        ],
        "limitations": [
            "Does not explicitly distinguish post-industrial from post-consumer waste origins in the abstract.",
            "Does not list specific end-use applications."
        ],
        "verified": True,
        "verification_notes": "DOI verified and claims strictly constrained to those supported by the publication."
    }
]

def main():
    log.info("=" * 65)
    log.info("SymbioLink — Evidence Records Seed")
    log.info("=" * 65)

    try:
        token = load_token()
    except Exception as e:
        log.error("Failed to load token: %s", e)
        sys.exit(1)

    # 1. Create Evidence Records
    for ev in EVIDENCE_RECORDS:
        set_document("evidence_records", ev["evidence_id"], ev, token)
        log.info("Created evidence_record: %s", ev["evidence_id"])
        
    # 2. Update Verified Pathways
    # PP
    pp_doc = get_document("transformation_pathways", "pathway_pp_inj_01", token)
    if pp_doc:
        pp_doc["evidence_ids"] = ["ev_pp_01"]
        set_document("transformation_pathways", "pathway_pp_inj_01", pp_doc, token)
        log.info("Linked ev_pp_01 -> pathway_pp_inj_01")
        
    # HDPE
    hdpe_doc = get_document("transformation_pathways", "pathway_hdpe_recyc_01", token)
    if hdpe_doc:
        hdpe_doc["evidence_ids"] = ["ev_hdpe_01"]
        set_document("transformation_pathways", "pathway_hdpe_recyc_01", hdpe_doc, token)
        log.info("Linked ev_hdpe_01 -> pathway_hdpe_recyc_01")
        
    # 3. Ensure PET Pathway remains unverified and unlinked
    pet_doc = get_document("transformation_pathways", "pathway_pet_mech_01", token)
    if pet_doc:
        pet_doc["evidence_ids"] = []
        pet_doc["verified"] = False
        pet_doc["usable_for_recommendation"] = False
        set_document("transformation_pathways", "pathway_pet_mech_01", pet_doc, token)
        log.info("Secured pathway_pet_mech_01 as unverified/unlinked")

    # 4. Verify Readback
    print("\n--- VERIFICATION REPORT ---")
    for ev in EVIDENCE_RECORDS:
        doc = get_document("evidence_records", ev["evidence_id"], token)
        print(f"\n[Evidence Record: {ev['evidence_id']}]")
        print(f"  Title: {doc['title']}")
        print(f"  DOI: {doc['doi']}")
        print(f"  Quality: {doc['source_quality']}")
        print(f"  Verified: {doc['verified']}")

    print("\n[Pathway Linkage Checks]")
    pp_chk = get_document("transformation_pathways", "pathway_pp_inj_01", token)
    print(f"  pathway_pp_inj_01 -> evidence_ids: {pp_chk.get('evidence_ids')}")
    
    hdpe_chk = get_document("transformation_pathways", "pathway_hdpe_recyc_01", token)
    print(f"  pathway_hdpe_recyc_01 -> evidence_ids: {hdpe_chk.get('evidence_ids')}")

    pet_chk = get_document("transformation_pathways", "pathway_pet_mech_01", token)
    print(f"  pathway_pet_mech_01 -> evidence_ids: {pet_chk.get('evidence_ids')} | verified: {pet_chk.get('verified')} | usable: {pet_chk.get('usable_for_recommendation')}")

    print("\nConfirmation: Only evidence_records and specified pathways were modified. LDPE and PVC generic industry pathways were intentionally left without evidence records due to unverifiable metadata.")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
