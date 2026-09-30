"""
SymbioLink — Verify patched pathways
"""
import json, urllib.request, sys
from patch_pathways import load_token, get_document

def verify():
    token = load_token()
    for pid in ["pathway_pet_mech_01", "pathway_hdpe_recyc_01"]:
        doc = get_document(pid, token)
        print(f"\n--- {pid} ---")
        print(json.dumps(doc, indent=2))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    verify()
