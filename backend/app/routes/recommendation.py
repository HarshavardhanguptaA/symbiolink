from fastapi import APIRouter, HTTPException, Request
from app.models.recommendation import RecommendationRequest
from app.matching_engine import run_matching_engine
from app.firebase import read_collection

router = APIRouter()

_cached_db_data = {}

@router.post("/recommend")
def get_recommendation(profile: RecommendationRequest):
    global _cached_db_data
    try:
        if not _cached_db_data:
            _cached_db_data = {
                "transformation_pathways": read_collection("transformation_pathways"),
                "evidence_records": read_collection("evidence_records"),
                "application_requirements": read_collection("application_requirements")
            }
            
        profile_dict = profile.model_dump()
        from app.services.recommendation_orchestrator import generate_recommendation
        result = generate_recommendation(profile_dict, _cached_db_data)
        
        # Check if recommendations were generated
        if not result.get("recommendations"):
            raise HTTPException(status_code=404, detail="No viable recommendation found")
            
        # Handle empty research due to rate limiting or failure
        if result["research"].get("papers_considered", 0) == 0:
            result["research"]["research_available"] = False
            result["research"]["status"] = "OpenAlex retrieval failed or rate limited"
        else:
            result["research"]["research_available"] = True
            result["research"]["status"] = "success"
            
        return result
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/evidence")
def get_all_evidence():
    try:
        evidence = read_collection("evidence_records")
        return evidence
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

