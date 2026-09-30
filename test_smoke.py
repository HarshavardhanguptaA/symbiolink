"""
Real Integration Smoke Test
===========================
Calls recommendation_orchestrator.generate_recommendation()
using the actual Firestore connection (via firebase_cli_creds).
"""
import sys
import io
import json
import logging

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="[%(levelname)s] %(name)s: %(message)s")

from backend.app.services.recommendation_orchestrator import generate_recommendation
from backend.app.matching_engine import get_collection

def main():
    print("Loading actual Firestore data via backend.app.firebase...")
    try:
        from backend.app.firebase import read_collection
        db_data = {
            "transformation_pathways": read_collection("transformation_pathways"),
            "evidence_records": read_collection("evidence_records"),
            "application_requirements": read_collection("application_requirements")
        }
    except Exception as e:
        print(f"Failed to load DB data from Firestore: {e}")
        sys.exit(1)

    profile = {
      "industry": "Plastic Manufacturing",
      "process": "Injection Molding",
      "material": "PP",
      "waste_type": "Sprues, runners and rejected parts",
      "quantity_kg_month": 500,
      "location": "Coimbatore, Tamil Nadu"
    }
    
    print("\nRunning smoke test with profile:")
    print(json.dumps(profile, indent=2))
    
    result = generate_recommendation(profile, db_data)
    
    recs = result.get("recommendations", [])
    excluded = result.get("deterministic_match", {}).get("excluded_pathways", [])
    
    print("\n" + "="*50)
    print("SMOKE TEST RESULTS")
    print("="*50)
    print(f"Function completed successfully.")
    
    has_pp = any(r["pathway_id"] == "pathway_pp_inj_01" for r in recs)
    print(f"Deterministic PP pathway is present: {has_pp}")
    
    if has_pp:
        pp_rec = next(r for r in recs if r["pathway_id"] == "pathway_pp_inj_01")
        has_ev_pp_01 = "ev_pp_01" in pp_rec.get("firestore_evidence_ids", [])
        print(f"ev_pp_01 remains present: {has_ev_pp_01}")
        
        research = pp_rec.get("research_evidence", [])
        print(f"Research evidence attached: {len(research)} papers")
        if research:
            print(f"First research paper: {research[0].get('title')}")
    
    unverified_pet_excluded = any(e["pathway_id"] == "pathway_pet_blow_01" for e in excluded)
    print(f"Unverified PET pathway is excluded: {unverified_pet_excluded}")
    
    print("\nFinished smoke test.")

if __name__ == "__main__":
    main()
