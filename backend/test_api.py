import requests
import json

base_url = "http://127.0.0.1:8000/api"

print("--- Testing /health ---")
try:
    r = requests.get("http://127.0.0.1:8000/health")
    print(r.status_code, r.text)
except Exception as e:
    print(e)

print("\n--- Testing /api/recommend (PP) ---")
payload_pp = {
  "industry": "Plastic Manufacturing",
  "process": "Injection Molding",
  "material": "PP",
  "waste_type": "Sprues, runners, off-spec parts",
  "quantity_kg_month": 500,
  "location": "Coimbatore, Tamil Nadu"
}
try:
    r = requests.post(f"{base_url}/recommend", json=payload_pp)
    print(r.status_code)
    res = r.json().get("deterministic_match", {})
    print("Candidates found:", len(res.get("candidates", [])))
    print("Excluded pathways:", len(res.get("excluded_pathways", [])))
except Exception as e:
    print(e)

print("\n--- Testing /api/recommend (PET) ---")
payload_pet = payload_pp.copy()
payload_pet["material"] = "PET"
try:
    r = requests.post(f"{base_url}/recommend", json=payload_pet)
    print(r.status_code)
    res = r.json().get("deterministic_match", {})
    excluded = res.get("excluded_pathways", [])
    print("Excluded pathways:", len(excluded))
    pet_excluded = [e for e in excluded if "PET" in e.get("reason", "")]
    if pet_excluded:
        print("PET excluded reason:", pet_excluded[0]["reason"])
    else:
        print("PET pathway exclusion details not explicitly checked by reason text.")
except Exception as e:
    print(e)
