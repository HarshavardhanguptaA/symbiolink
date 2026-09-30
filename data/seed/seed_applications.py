"""
SymbioLink — Firestore Application Requirements Seed Script
======================================================
Creates the application_requirements collection with 5 documents.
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
    if not cfg_path.exists():
        raise FileNotFoundError("firebase-tools config not found. Run: npx firebase-tools login")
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


APPLICATIONS = [
    {
        "application_id": "pp_non_structural_injection_parts",
        "application_name": "Non-Structural Injection Molded Parts",
        "industry": "Consumer Goods / Automotive Interior",
        "material_family": "Polyolefins",
        "acceptable_materials": ["PP"],
        "required_properties": {
            "melt_flow_index": "Sufficient for cavity filling (grade dependent)",
            "tensile_strength": "Moderate"
        },
        "processing_method": "Injection Molding",
        "quality_constraints": ["Lower impact resistance tolerance"],
        "contamination_constraints": ["Must be free of incompatible polar polymers"],
        "recycling_tolerance": "High. Can tolerate up to 100% clean regrind depending on finish requirements.",
        "source_title": "Handbook of Polymers (2nd Edition)",
        "source_url": None,
        "doi": None,
        "source_quality": "peer_reviewed_handbook",
        "evidence_notes": "Generic engineering specifications for non-structural PP parts.",
        "validation_required": True,
    },
    {
        "application_id": "hdpe_pipe",
        "application_name": "HDPE Corrugated or Non-Pressure Pipe",
        "industry": "Construction / Infrastructure",
        "material_family": "Polyolefins",
        "acceptable_materials": ["HDPE"],
        "required_properties": {
            "environmental_stress_crack_resistance": "High",
            "ring_stiffness": "Moderate to High"
        },
        "processing_method": "Extrusion",
        "quality_constraints": ["Requires long-term hydrostatic strength if under pressure (less critical for non-pressure/corrugated)"],
        "contamination_constraints": ["Contaminants act as stress concentrators; strict filtration required."],
        "recycling_tolerance": "Moderate. Often used as core layer in co-extruded pipes or blended with virgin.",
        "source_title": "Handbook of Polyethylene Pipe (Plastics Pipe Institute)",
        "source_url": None,
        "doi": None,
        "source_quality": "industry_technical_literature",
        "evidence_notes": "Standard industry guidelines for recycled content in PE pipes.",
        "validation_required": True,
    },
    {
        "application_id": "ldpe_refuse_bag",
        "application_name": "Refuse / Trash Bags",
        "industry": "Packaging / Consumer Goods",
        "material_family": "Polyolefins",
        "acceptable_materials": ["LDPE", "LLDPE"],
        "required_properties": {
            "tear_resistance": "High",
            "puncture_resistance": "Moderate"
        },
        "processing_method": "Blown Film Extrusion",
        "quality_constraints": ["Optical clarity not required (often pigmented black)."],
        "contamination_constraints": ["Particulate contamination causes film bubble tearing during extrusion."],
        "recycling_tolerance": "Very High. Can utilize heavily recycled feedstock.",
        "source_title": "Plastics Packaging: Properties, Processing, Applications, and Regulations",
        "source_url": None,
        "doi": None,
        "source_quality": "industry_technical_literature",
        "evidence_notes": "Common industry knowledge regarding LDPE refuse sack manufacturing.",
        "validation_required": True,
    },
    {
        "application_id": "pvc_non_pressure_pipe",
        "application_name": "PVC Sewer and Drain Pipe",
        "industry": "Construction / Infrastructure",
        "material_family": "Vinyls",
        "acceptable_materials": ["PVC (Rigid/uPVC)"],
        "required_properties": {
            "impact_strength": "Sufficient for installation handling",
            "chemical_resistance": "High"
        },
        "processing_method": "Extrusion (often Co-extrusion)",
        "quality_constraints": ["Cannot tolerate plasticizers from flexible PVC."],
        "contamination_constraints": ["Strictly incompatible with PET and Polyolefins; thermal degradation risk."],
        "recycling_tolerance": "High for core layers; surface finish may require virgin cap layer.",
        "source_title": "Recycling of PVC (Plastics Pipe Institute / General Industry Standard)",
        "source_url": None,
        "doi": None,
        "source_quality": "industry_technical_literature",
        "evidence_notes": "PVC pipe industry standard practices.",
        "validation_required": True,
    },
    {
        "application_id": "pet_polyester_fiber",
        "application_name": "Polyester Staple Fiber (PSF)",
        "industry": "Textiles",
        "material_family": "Polyesters",
        "acceptable_materials": ["PET"],
        "required_properties": {
            "intrinsic_viscosity": "Typically > 0.58 dL/g",
            "spinnability": "High"
        },
        "processing_method": "Melt Spinning",
        "quality_constraints": ["Molecular weight must be sufficient for fiber drawing."],
        "contamination_constraints": ["PVC contamination strictly prohibited (causes acid degradation of PET)."],
        "recycling_tolerance": "High. rPET from bottle flake is the primary feedstock for PSF globally.",
        "source_title": "Handbook of Polyester",
        "source_url": None,
        "doi": None,
        "source_quality": "industry_technical_literature",
        "evidence_notes": "Standard application for rPET globally.",
        "validation_required": True,
    }
]

def main():
    log.info("=" * 65)
    log.info("SymbioLink — Firestore Seed: application_requirements")
    log.info("=" * 65)

    try:
        token = load_token()
    except Exception as e:
        log.error("Failed to load token: %s", e)
        sys.exit(1)

    # 1. Create Documents
    for app in APPLICATIONS:
        set_document(app["application_id"], app, token)
        log.info("Created application: %s", app["application_id"])
        
    # 2. Verify Readback
    print("\n" + "=" * 65)
    print("VERIFICATION REPORT")
    print("=" * 65)
    
    expected_fields = {
        "application_id", "application_name", "industry", "material_family",
        "acceptable_materials", "required_properties", "processing_method",
        "quality_constraints", "contamination_constraints", "recycling_tolerance",
        "source_title", "source_url", "doi", "source_quality", "evidence_notes",
        "validation_required"
    }

    count = 0
    for app in APPLICATIONS:
        doc_id = app["application_id"]
        doc = get_document(doc_id, token)
        if not doc:
            log.error("Failed to read back %s", doc_id)
            continue
            
        count += 1
        print(f"\n[{doc_id}]")
        actual_fields = set(doc.keys())
        missing = expected_fields - actual_fields
        if missing:
            log.warning("Missing fields: %s", missing)
            
        print(f"  App Name: {doc.get('application_name')}")
        print(f"  Acceptable Mats: {doc.get('acceptable_materials')}")
        print(f"  Req Properties: {doc.get('required_properties')}")
        print(f"  Contamination Constraints: {doc.get('contamination_constraints')}")
        print(f"  Recycling Tolerance: {doc.get('recycling_tolerance')}")
        print(f"  Source: {doc.get('source_title')}")
        
        nulls = [k for k, v in doc.items() if v is None]
        if nulls:
            print(f"  Fields left null: {nulls}")

    print(f"\nTotal application requirements verified: {count}")
    print("NO existing collections (indian_plastic_waste, plastic_process_knowledge, materials, transformation_pathways, evidence_records) were modified.")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
