from typing import Dict, Any

def match_network_candidate(supply: Dict[str, Any], demand: Dict[str, Any]) -> Dict[str, Any]:
    supply_mat = supply.get("material", "").lower()
    demand_mat = demand.get("material", "").lower()
    
    supply_words = set(supply_mat.replace('-', ' ').split())
    demand_words = set(demand_mat.replace('-', ' ').split())
    
    # Simple heuristic: if they share any word > 2 chars, call it a match
    shared = {w for w in supply_words.intersection(demand_words) if len(w) > 2}
    material_match = "PASS" if (shared or supply_mat in demand_mat or demand_mat in supply_mat) else "FAIL"
    
    sq = float(supply.get("quantity", 0))
    dmin = float(demand.get("required_quantity_min", 0))
    dmax = float(demand.get("required_quantity_max", float('inf')))
    
    if dmin <= sq <= dmax:
        quantity_match = "PASS"
        coverage = 100
    elif sq > dmax:
        quantity_match = "PARTIAL"
        coverage = 100
    elif sq < dmin:
        quantity_match = "PARTIAL"
        coverage = round((sq / dmin) * 100) if dmin > 0 else 0
    else:
        quantity_match = "FAIL"
        coverage = 0
        
    return {
        "material_match": material_match,
        "quantity_match": quantity_match,
        "quantity_coverage_percent": coverage,
        "form_match": "WARNING",
        "processing_match": "WARNING",
        "contamination_match": "PASS" if supply.get("contamination") == demand.get("max_contamination") else "WARNING"
    }
