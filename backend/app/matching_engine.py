"""
SymbioLink — Deterministic Matching Engine
======================================================
Matches an MSME manufacturing profile to transformation pathways and target applications.
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# ── Token management for REST API ─────────────────────────────────────────────
FIREBASE_CLI_CLIENT_ID = "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
FIREBASE_CLI_CLIENT_SECRET = "j9iVZfS8ySqWFynDEGduoaoT"
PROJECT_ID = "symbiolink-ef050"
BASE_URL = f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}/databases/(default)/documents"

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

def _make_request(method: str, url: str, token: str) -> dict:
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    req = urllib.request.Request(url, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        raise

def from_firestore(fv):
    if "stringValue" in fv: return fv["stringValue"]
    if "integerValue" in fv: return int(fv["integerValue"])
    if "doubleValue" in fv: return float(fv["doubleValue"])
    if "booleanValue" in fv: return fv["booleanValue"]
    if "nullValue" in fv: return None
    if "arrayValue" in fv: return [from_firestore(v) for v in fv["arrayValue"].get("values", [])]
    if "mapValue" in fv: return {k: from_firestore(v) for k, v in fv["mapValue"].get("fields", {}).items()}
    return str(fv)

def get_collection(collection_name: str, token: str) -> list:
    url = f"{BASE_URL}/{collection_name}?pageSize=100"
    resp = _make_request("GET", url, token)
    docs = []
    for doc in resp.get("documents", []):
        doc_id = doc["name"].split("/")[-1]
        fields = {k: from_firestore(v) for k, v in doc.get("fields", {}).items()}
        fields["_id"] = doc_id
        docs.append(fields)
    return docs

# ── Matching Logic ────────────────────────────────────────────────────────────

def calculate_similarity(a: str, b: str) -> float:
    """Basic similarity for strings (e.g. process names, waste types)."""
    if not a or not b:
        return 0.0
    a_lower = a.lower()
    b_lower = b.lower()
    if a_lower == b_lower:
        return 1.0
    if a_lower in b_lower or b_lower in a_lower:
        return 0.8
    # Crude word overlap
    a_words = set(a_lower.replace(",", "").split())
    b_words = set(b_lower.replace(",", "").split())
    if not a_words or not b_words:
        return 0.0
    overlap = len(a_words.intersection(b_words))
    return overlap / max(len(a_words), len(b_words))

def evaluate_application(app: dict, profile: dict, pathway_output_mat: str) -> dict:
    """
    Evaluates a candidate application against the profile and pathway output.
    Returns requirement_checks, overall_status, and a score.
    """
    checks = {
        "material": "WARNING",
        "properties": "WARNING",
        "processing_method": "WARNING",
        "quality_constraints": "WARNING",
        "contamination_constraints": "WARNING",
        "recycling_tolerance": "WARNING"
    }
    
    notes = []
    
    # 1. Material
    acceptable_mats = [m.lower() for m in app.get("acceptable_materials", [])]
    profile_mat = profile.get("material", "").lower()
    
    if profile_mat in acceptable_mats or any(profile_mat in m for m in acceptable_mats):
        checks["material"] = "PASS"
    else:
        # Check against output material string roughly
        if any(m in (pathway_output_mat or "").lower() for m in acceptable_mats):
             checks["material"] = "PASS"
        else:
             checks["material"] = "FAIL"
             notes.append(f"Incompatible material: requires {acceptable_mats}")

    # 2. Properties (MSME profile usually lacks exact properties)
    req_props = app.get("required_properties", {})
    if not req_props:
        checks["properties"] = "PASS"
    else:
        # We don't have properties in profile -> WARNING
        checks["properties"] = "WARNING"
        notes.append("Missing material property data from MSME profile (e.g. MFI, strength).")
        
    # 3. Processing Method
    # Application processing method is for the buyer, so we just flag WARNING
    if app.get("processing_method"):
        checks["processing_method"] = "WARNING"
        notes.append("Buyer processing method compatibility unverified.")
    else:
        checks["processing_method"] = "PASS"
        
    # 4. Quality Constraints
    if app.get("quality_constraints"):
        checks["quality_constraints"] = "WARNING"
        notes.append("Quality constraints unverified.")
    else:
        checks["quality_constraints"] = "PASS"
        
    # 5. Contamination
    if app.get("contamination_constraints"):
        checks["contamination_constraints"] = "WARNING"
        notes.append("Contamination levels unknown.")
    else:
        checks["contamination_constraints"] = "PASS"
        
    # 6. Recycling Tolerance
    if app.get("recycling_tolerance"):
        checks["recycling_tolerance"] = "WARNING"
        notes.append("Actual recycling tolerance depends on grade.")
    else:
        checks["recycling_tolerance"] = "PASS"

    # Overall Status
    if any(v == "FAIL" for v in checks.values()):
        overall = "FAIL"
    elif any(v == "WARNING" for v in checks.values()):
        overall = "WARNING"
    else:
        overall = "PASS"
        
    # Calculate score
    weights = {
        "material": 0.30,
        "properties": 0.25,
        "processing_method": 0.15,
        "quality_constraints": 0.10,
        "contamination_constraints": 0.10,
        "recycling_tolerance": 0.10
    }
    
    score = 0.0
    for k, status in checks.items():
        if status == "PASS":
            score += weights[k]
        elif status == "WARNING":
            score += weights[k] * 0.5 # Partial credit for unknown/warning
            
    return {
        "application_id": app.get("_id"),
        "application_name": app.get("application_name"),
        "requirement_checks": checks,
        "overall_status": overall,
        "evidence_notes": notes,
        "_score": score
    }

def run_matching_engine(profile: dict, db_data: dict) -> dict:
    pathways = db_data.get("transformation_pathways", [])
    app_reqs = db_data.get("application_requirements", [])
    
    candidates = []
    excluded = []

    for pathway in pathways:
        pathway_id = pathway.get("_id")
        
        # ── HARD RULES ────────────────────────────────────────────────────────
        if pathway.get("usable_for_recommendation") is False:
            excluded.append({"pathway_id": pathway_id, "reason": "Pathway is marked as not usable for recommendation (unverified)."})
            print(f"DEBUG: excluded {pathway_id} because usable_for_recommendation is False")
            continue
            
        if profile.get("material", "").lower() != pathway.get("input_material", "").lower():
            excluded.append({"pathway_id": pathway_id, "reason": f"Material mismatch (Profile: {profile.get('material')}, Pathway: {pathway.get('input_material')})."})
            print(f"DEBUG: excluded {pathway_id} because material mismatch")
            continue
            
        evidence_ids = pathway.get("evidence_ids", [])
        if not evidence_ids and pathway.get("validation_required", True):
            excluded.append({"pathway_id": pathway_id, "reason": "Required evidence is unavailable."})
            print(f"DEBUG: excluded {pathway_id} because no evidence and validation required")
            continue

        # ── APPLICATION MATCHING ──────────────────────────────────────────────
        # Find relevant applications from application_requirements
        pathway_out_mat = pathway.get("output_material", "")
        eval_apps = []
        for app in app_reqs:
            # Quick check if application might accept this material to avoid evaluating irrelevant apps
            acceptable = [m.lower() for m in app.get("acceptable_materials", [])]
            prof_mat = profile.get("material", "").lower()
            if prof_mat in acceptable or any(prof_mat in m for m in acceptable) or any(m in pathway_out_mat.lower() for m in acceptable):
                eval_res = evaluate_application(app, profile, pathway_out_mat)
                if eval_res["overall_status"] != "FAIL":
                    eval_apps.append(eval_res)
                    
        if not eval_apps:
            application_match_score = 0.0
        else:
            # Average score of valid applications or max score
            application_match_score = max(app["_score"] for app in eval_apps)
            
        # Clean up internal score key for output
        out_apps = []
        for a in eval_apps:
            a_copy = dict(a)
            del a_copy["_score"]
            out_apps.append(a_copy)

        # ── SOFT MATCHING ─────────────────────────────────────────────────────
        process_match = calculate_similarity(profile.get("process", ""), pathway.get("input_process", ""))
        material_match = 1.0 # Passed hard rule
        waste_match = calculate_similarity(profile.get("waste_type", ""), pathway.get("input_waste", ""))
        transformation_match = 1.0 if pathway.get("transformation") else 0.0
        evidence_score = 1.0 if evidence_ids else 0.0

        # MVP Score Calculation
        total_score = (
            0.25 * process_match +
            0.25 * material_match +
            0.20 * waste_match +
            0.15 * transformation_match +
            0.10 * application_match_score +
            0.05 * evidence_score
        )
        
        candidates.append({
            "pathway_id": pathway_id,
            "transformation": pathway.get("transformation", "Mechanical re-extrusion / blending with virgin PP"),
            "output_material": pathway_out_mat,
            "applications": out_apps,
            "component_scores": {
                "process_match": round(process_match, 2),
                "material_match": round(material_match, 2),
                "waste_match": round(waste_match, 2),
                "transformation_match": round(transformation_match, 2),
                "application_match": round(application_match_score, 2),
                "evidence_score": round(evidence_score, 2),
            },
            "total_score": round(total_score, 3),
            "evidence_ids": evidence_ids,
            "validation_required": pathway.get("validation_required", True)
        })

    # Sort candidates by total score
    candidates.sort(key=lambda x: x["total_score"], reverse=True)
    
    return {
        "input_profile": profile,
        "not_used_in_v1_scoring": [
            "quantity_kg_month",
            "location"
        ],
        "score_interpretation": "MVP heuristic ranking; not a validated technical feasibility score",
        "known_unknowns": [
            "Actual polymer grade (MFI, density)",
            "Specific mechanical properties (tensile, impact)",
            "Exact contamination levels or types",
            "Thermal/processing history of the waste"
        ],
        "candidates": candidates,
        "excluded_pathways": excluded
    }

def main():
    try:
        token = load_token()
    except Exception as e:
        print(f"Failed to load token: {e}")
        sys.exit(1)

    print("Loading Firestore data...")
    db_data = {
        "transformation_pathways": get_collection("transformation_pathways", token),
        "evidence_records": get_collection("evidence_records", token),
        "application_requirements": get_collection("application_requirements", token)
    }

    test_profile = {
      "industry": "Plastic Manufacturing",
      "process": "Injection Molding",
      "material": "PP",
      "waste_type": "Sprues, runners, off-spec parts",
      "quantity_kg_month": 500,
      "location": "Coimbatore, Tamil Nadu"
    }

    print("\nRunning Matching Engine...")
    result = run_matching_engine(test_profile, db_data)
    
    print("\n" + "=" * 65)
    print("MATCHING PIPELINE RESULTS")
    print("=" * 65)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
