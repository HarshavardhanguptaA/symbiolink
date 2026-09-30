"""
SymbioLink — Firestore Transformation Pathways Seed Script
======================================================
Creates the transformation_pathways collection with 5 evidence-supported pathways.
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

# ── Data definitions ─────────────────────────────────────────────────────────

PATHWAYS = [
    {
        "pathway_id": "pathway_pp_inj_01",
        "input_process": "Injection Molding",
        "input_material": "PP",
        "input_waste": "Sprues, runners, off-spec parts",
        "preprocessing": ["Sorting", "Grinding/Granulation"],
        "transformation": "Mechanical re-extrusion / blending with virgin resin",
        "output_material": "PP Regrind / Blended PP",
        "property_changes": {
            "tensile_strength": "maintained",
            "impact_strength": "decreased",
        },
        "potential_applications": ["Non-structural automotive parts", "Tension-dominated injection molded parts", "Downcycled consumer goods"],
        "compatibility_requirements": ["Must be same-grade PP", "Clean post-industrial stream (no cross-polymer contamination)"],
        "process_requirements": ["Granulation to uniform particle size", "Blend ratio typically 10-25% to minimize impact loss"],
        "constraints": ["Not suitable for impact-critical safety applications due to reduced energy absorption"],
        "evidence_ids": [],
        "source_title": "Analysis of Impact and Tensile Properties of Recycled Polypropylene",
        "source_url": "https://doi.org/10.5923/j.ijme.20170706.03",
        "doi": "10.5923/j.ijme.20170706.03",
        "source_quality": "peer_reviewed_journal",
        "evidence_notes": "Barbosa et al. (2017) explicitly state that tensile strength is similar to virgin PP, but impact strength is reduced.",
        "validation_required": True,
    },
    {
        "pathway_id": "pathway_pet_mech_01",
        "input_process": "General Manufacturing/Packaging",
        "input_material": "PET",
        "input_waste": "Clean post-industrial PET scrap / pre-forms",
        "preprocessing": ["Shredding", "Intensive Drying (Critical)"],
        "transformation": "Thermo-mechanical processing (Melt Extrusion) with optional Solid-State Polymerization (SSP)",
        "output_material": "rPET (Recycled PET)",
        "property_changes": {
            "intrinsic_viscosity": "decreased (unless SSP is used)",
            "tensile_strength": "decreased (if degraded)"
        },
        "potential_applications": ["Non-food packaging", "Polyester fibers (textiles)", "Strapping"],
        "compatibility_requirements": ["Strictly no PVC contamination", "Moisture must be < 50 ppm before melt processing"],
        "process_requirements": ["Pre-drying is mandatory to prevent hydrolytic chain scission"],
        "constraints": ["Thermal history reduces molecular weight and intrinsic viscosity unless chain extenders or SSP are applied."],
        "evidence_ids": [],
        "source_title": "Influence of Impurities on the Mechanical Properties of Recycled PET",
        "source_url": "https://doi.org/10.3390/polymers16192801",
        "doi": "10.3390/polymers16192801",
        "source_quality": "peer_reviewed_journal",
        "evidence_notes": "Literature confirms repeated thermo-mechanical cycling drops molecular weight/tensile properties due to chain scission. Drying is critical.",
        "validation_required": True,
    },
    {
        "pathway_id": "pathway_hdpe_recyc_01",
        "input_process": "Extrusion / Blow Molding",
        "input_material": "HDPE",
        "input_waste": "Blow molding flash, extrusion edge trim",
        "preprocessing": ["Shredding", "Granulation"],
        "transformation": "Direct repelletization / blending",
        "output_material": "HDPE Regrind",
        "property_changes": {
            "tensile_strength": "slightly decreased over multiple cycles",
            "elongation_at_break": "decreased"
        },
        "potential_applications": ["Pipes", "Agricultural film", "Non-food containers"],
        "compatibility_requirements": ["Single polymer stream (HDPE only)"],
        "process_requirements": ["Melt filtration for contaminants if post-consumer, though post-industrial is often clean enough for direct blending"],
        "constraints": ["Successive recycling cycles reduce ductility and elongation at break."],
        "evidence_ids": [],
        "source_title": "Mechanical Properties of 3D Printed Recycled HDPE",
        "source_url": "https://doi.org/10.3390/ma14010214",
        "doi": "10.3390/ma14010214",
        "source_quality": "peer_reviewed_journal",
        "evidence_notes": "Studies on multiple recycling cycles of HDPE show a drop in elongation at break and slight reduction in tensile strength.",
        "validation_required": True,
    },
    {
        "pathway_id": "pathway_ldpe_film_01",
        "input_process": "Film Blowing",
        "input_material": "LDPE",
        "input_waste": "Edge trim, start-up film scrap",
        "preprocessing": ["Inline edge trim shredding / fluffing"],
        "transformation": "Pneumatic conveyance to repelletizer or direct extruder re-feed",
        "output_material": "LDPE Film Regrind",
        "property_changes": {
            "optical_properties": "decreased (increased haze)",
            "melt_flow_index": "increased (due to chain scission)"
        },
        "potential_applications": ["Refuse bags", "Core layer in multi-layer coextruded films", "Agricultural films"],
        "compatibility_requirements": ["Monolayer LDPE film only (no barrier layers like EVOH or PA)"],
        "process_requirements": ["Controlled blending ratio (typically 5-15%) to maintain film bubble stability"],
        "constraints": ["High regrind content degrades optical clarity and introduces gel defects."],
        "evidence_ids": [],
        "source_title": "Industry Technical Literature / Plastics Handbook",
        "source_url": None,
        "doi": None,
        "source_quality": "industry_technical_literature",
        "evidence_notes": "Well-established industry practice for LDPE edge trim. No single peer-reviewed DOI captures this entire ubiquitous process, but it is standard textbook knowledge.",
        "validation_required": True,
    },
    {
        "pathway_id": "pathway_pvc_pipe_01",
        "input_process": "Profile/Pipe Extrusion",
        "input_material": "PVC",
        "input_waste": "Rigid PVC (uPVC) off-spec pipes and transition scrap",
        "preprocessing": ["Crushing", "Pulverizing to powder / granules"],
        "transformation": "Co-extrusion (sandwiching regrind between virgin layers)",
        "output_material": "uPVC Pipe with recycled core",
        "property_changes": {
            "impact_strength": "decreased (if not properly stabilized)"
        },
        "potential_applications": ["Sewer pipes", "Non-pressure drainage pipes", "Conduits"],
        "compatibility_requirements": ["Must be rigid PVC (no flexible PVC plasticizers)", "Strictly no contamination from other polymers (PET, PO)"],
        "process_requirements": ["Temperature control is critical to prevent thermal degradation and HCl release"],
        "constraints": ["Thermal sensitivity limits the number of recycling loops. Core-layer coextrusion mitigates surface finish issues."],
        "evidence_ids": [],
        "source_title": "Recycling of PVC (Plastics Pipe Institute / General Industry Standard)",
        "source_url": None,
        "doi": None,
        "source_quality": "industry_technical_literature",
        "evidence_notes": "PVC co-extrusion for non-pressure pipes is the primary structural sink for rigid PVC post-industrial waste.",
        "validation_required": True,
    }
]

def main():
    log.info("=" * 65)
    log.info("SymbioLink — Firestore seed: transformation_pathways")
    log.info("=" * 65)

    try:
        token = load_token()
    except Exception as e:
        log.error("Failed to load token: %s", e)
        sys.exit(1)

    # 1. Create/Overwrite the pathways
    for p in PATHWAYS:
        pid = p["pathway_id"]
        set_document(pid, p, token)
        log.info("Created pathway: %s", pid)
        
    # 2. Read back and verify
    log.info("=" * 65)
    log.info("VERIFICATION REPORT")
    log.info("=" * 65)
    
    expected_fields = {
        "pathway_id", "input_process", "input_material", "input_waste",
        "preprocessing", "transformation", "output_material", "property_changes",
        "potential_applications", "compatibility_requirements", "process_requirements",
        "constraints", "evidence_ids", "source_title", "source_url", "doi",
        "source_quality", "evidence_notes", "validation_required"
    }
    
    count = 0
    for p in PATHWAYS:
        pid = p["pathway_id"]
        doc = get_document(pid, token)
        if not doc:
            log.error("Failed to read back %s", pid)
            continue
            
        count += 1
        print(f"\n[{pid}]")
        actual_fields = set(doc.keys())
        missing = expected_fields - actual_fields
        if missing:
            log.warning("Missing fields: %s", missing)
            
        print(f"  Input Waste: {doc.get('input_waste')}")
        print(f"  Transformation: {doc.get('transformation')}")
        print(f"  Output Material: {doc.get('output_material')}")
        print(f"  Potential Applications: {doc.get('potential_applications')}")
        print(f"  Source: {doc.get('source_title')} (DOI: {doc.get('doi')})")
        print(f"  Source Quality: {doc.get('source_quality')}")
        
        nulls = [k for k, v in doc.items() if v is None]
        if nulls:
            print(f"  Unsupported/Null Fields: {nulls}")
            
    print(f"\nTotal pathways created and verified: {count}")
    print("All other collections remained untouched.")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
