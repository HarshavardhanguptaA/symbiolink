import urllib.request
import urllib.error
import json

pp_profile = {
  "industry": "Plastic Manufacturing",
  "process": "Injection Molding",
  "material": "PP",
  "waste_type": "Sprues, runners, off-spec parts",
  "quantity_kg_month": 500,
  "location": "Coimbatore, Tamil Nadu"
}

pet_profile = {
  "industry": "Plastic Manufacturing",
  "process": "Injection Molding",
  "material": "PET",
  "waste_type": "Sprues, runners, off-spec parts",
  "quantity_kg_month": 500,
  "location": "Coimbatore, Tamil Nadu"
}

def test_profile(profile, name):
    print(f"\n--- Testing {name} Profile ---")
    data = json.dumps(profile).encode('utf-8')
    req = urllib.request.Request("http://localhost:8000/api/recommend", data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            candidates = result.get('recommendations', [])
            print(f"Candidates found: {len(candidates)}")
            for c in candidates:
                print(f" - Candidate: {c.get('pathway_id')}, Output: {c.get('output_material')}, Validation Required: {c.get('validation_required')}")
                print(f"   Total Score: {c.get('total_score')}")
                print(f"   Evidence: {c.get('research_evidence')}")
    except urllib.error.HTTPError as e:
        print(f"Error: {e.code} - {e.read().decode()}")

test_profile(pp_profile, "PP")
test_profile(pet_profile, "PET")
