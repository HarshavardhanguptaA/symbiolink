from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.firebase import get_db
from app.config import settings

router = APIRouter()

@router.post("/register")
def register_to_network(profile: Dict[str, Any]):
    if settings.app_env == "development" or settings.offline_demo:
        raise HTTPException(status_code=403, detail="Local development is read-only")
    db = get_db()
    if not db:
        # Fallback gracefully if no DB
        return {"status": "success", "message": "Simulated local success (No Firestore)"}
    try:
        doc_id = profile.get('facility_id', 'unknown')
        db.collection("symbiosis_network").document(doc_id).set(profile)
        return {"status": "success"}
    except Exception as e:
        # Fail gracefully
        return {"status": "error", "message": str(e)}

@router.get("/demands")
def get_network_demands():
    if settings.offline_demo:
        return []
    db = get_db()
    if not db:
        # Return mocked data if firestore fails
        return []
        
    try:
        docs = db.collection("symbiosis_network").where("network_visibility", "==", "public_demo").stream()
        results = []
        for doc in docs:
            data = doc.to_dict()
            if "material_demands" in data and len(data["material_demands"]) > 0:
                results.append({
                    "facility_id": data.get("facility_id", doc.id),
                    "company_name": data.get("company_name"),
                    "industry_sector": data.get("industry_sector"),
                    "city": data.get("location", "").split(",")[0] if data.get("location") else "",
                    "state": data.get("location", "").split(",")[-1].strip() if "," in data.get("location", "") else "",
                    "material_demands": data["material_demands"]
                })
        return results
    except Exception as e:
        print(f"Error fetching demands: {e}")
        return []
