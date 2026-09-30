import urllib.request
import urllib.error
import json

pp_profile = {
  "industry": "Plastic Manufacturing",
  "process": "Injection Molding",
  "material": "PP",
  "waste_type": "Sprues, runners and rejected parts",
  "quantity_kg_month": 500,
  "location": "Coimbatore, Tamil Nadu"
}

pet_profile = {
  "industry": "Plastic Manufacturing",
  "process": "Injection Molding",
  "material": "PET",
  "waste_type": "Sprues, runners and rejected parts",
  "quantity_kg_month": 500,
  "location": "Coimbatore, Tamil Nadu"
}

invalid_profile = {
  "industry": "Plastic Manufacturing",
  "process": "Injection Molding"
}

def check_health():
    print("\n--- Testing GET /api/health ---")
    req = urllib.request.Request("http://localhost:8000/api/health", method="GET")
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            print(json.dumps(result, indent=2))
    except urllib.error.HTTPError as e:
        print(f"Error: {e.code} - {e.read().decode()}")

def test_profile(profile, name):
    print(f"\n--- Testing {name} Profile ---")
    data = json.dumps(profile).encode('utf-8')
    req = urllib.request.Request("http://localhost:8000/api/recommend", data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            
            recs = result.get('recommendations', [])
            print(f"Recommendations found: {len(recs)}")
            for c in recs:
                print(f" - Candidate: {c.get('pathway_id')}, Output: {c.get('output_material')}, Validation Required: {c.get('validation_required')}")
                print(f"   Attached Research: {len(c.get('research_evidence', []))}")
                
            research = result.get('research', {})
            print(f"\nResearch section:")
            print(f" - Available: {research.get('research_available')}")
            print(f" - Status: {research.get('status')}")
            print(f" - Papers considered: {research.get('papers_considered')}")
            
            excluded = result.get('deterministic_match', {}).get('excluded_pathways', [])
            for e in excluded:
                print(f" - Excluded: {e.get('pathway_id')}, Reason: {e.get('reason')}")
            
    except urllib.error.HTTPError as e:
        print(f"Error: {e.code} - {e.read().decode()}")
    except Exception as e:
        print(f"Connection Error: {e}")

check_health()
test_profile(pp_profile, "PP")
test_profile(pet_profile, "PET")
test_profile(invalid_profile, "INVALID")
