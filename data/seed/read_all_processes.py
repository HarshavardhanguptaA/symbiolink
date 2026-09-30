"""
SymbioLink — Read new plastic_process_knowledge v2 documents from Firestore.
Dumps each document as ASCII-safe JSON to avoid Windows console encoding issues.
"""
import json, time, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

PROJECT_ID = "symbiolink-ef050"
COLLECTION  = "plastic_process_knowledge"
BASE_URL    = (
    f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}"
    f"/databases/(default)/documents/{COLLECTION}"
)
NEW_DOCS = [
    "injection_molding_v2",
    "extrusion_v2",
    "blow_molding",
    "film_blowing",
    "extrusion_compounding",
]

FIREBASE_CLI_CLIENT_ID     = "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
FIREBASE_CLI_CLIENT_SECRET = "j9iVZfS8ySqWFynDEGduoaoT"

def load_token():
    cfg = json.loads(
        (Path.home() / ".config" / "configstore" / "firebase-tools.json")
        .read_text(encoding="utf-8")
    )
    tokens = cfg.get("tokens", {})
    at = tokens.get("access_token", "")
    exp = tokens.get("expires_at", 0)
    if not at or time.time() > (exp / 1000) - 60:
        payload = urllib.parse.urlencode({
            "client_id":     FIREBASE_CLI_CLIENT_ID,
            "client_secret": FIREBASE_CLI_CLIENT_SECRET,
            "grant_type":    "refresh_token",
            "refresh_token": tokens["refresh_token"],
        }).encode()
        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=payload, method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            at = json.loads(r.read())["access_token"]
    return at

def from_fs(fv):
    if "stringValue"  in fv: return fv["stringValue"]
    if "integerValue" in fv: return int(fv["integerValue"])
    if "doubleValue"  in fv: return float(fv["doubleValue"])
    if "booleanValue" in fv: return fv["booleanValue"]
    if "nullValue"    in fv: return None
    if "arrayValue"   in fv: return [from_fs(v) for v in fv["arrayValue"].get("values", [])]
    if "mapValue"     in fv: return {k: from_fs(v) for k, v in fv["mapValue"].get("fields", {}).items()}
    return str(fv)

token = load_token()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

for doc_id in NEW_DOCS:
    url = f"{BASE_URL}/{doc_id}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw    = json.loads(resp.read())
            fields = {k: from_fs(v) for k, v in raw.get("fields", {}).items()}
            print(f"\n{'='*70}")
            print(f"DOCUMENT: {COLLECTION}/{doc_id}  [{len(fields)} fields]")
            print("="*70)
            print(json.dumps(fields, indent=2, ensure_ascii=True))
    except urllib.error.HTTPError as e:
        print(f"\n[{doc_id}] HTTP {e.code} — not found")

print("\nDone.")
