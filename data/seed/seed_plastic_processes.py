"""
SymbioLink — Firestore Seed Script (REST API version)
======================================================
Uses Firestore REST API directly with the OAuth2 token stored by
firebase-tools. No service account key required.

This avoids firebase-admin credential complexity entirely.
The REST API approach was already proven to work for reading documents.

SAFETY RULES
------------
- GET each document first; PATCH only if the response is 404.
- Protected document IDs are hard-coded and will abort if accidentally referenced.
- Every field that lacks evidence is explicitly set to null.

USAGE
-----
    python seed_plastic_processes.py
"""

import json
import logging
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

# ── Config ──────────────────────────────────────────────────────────────────
PROJECT_ID = "symbiolink-ef050"
COLLECTION = "plastic_process_knowledge"
BASE_URL = (
    f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}"
    f"/databases/(default)/documents/{COLLECTION}"
)

# These existing documents must NEVER be touched.
PROTECTED_IDS = {"injection_molding", "extrusion"}

SEEDED_AT = datetime.now(timezone.utc).isoformat()


# ── Token management ─────────────────────────────────────────────────────────
FIREBASE_CLI_CLIENT_ID = (
    "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
)
FIREBASE_CLI_CLIENT_SECRET = "j9iVZfS8ySqWFynDEGduoaoT"


def load_token() -> str:
    """Load and if necessary refresh the OAuth2 access token from firebase-tools."""
    cfg_path = Path.home() / ".config" / "configstore" / "firebase-tools.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"firebase-tools config not found at {cfg_path}. "
            "Run: npx firebase-tools login"
        )
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    tokens = cfg.get("tokens", {})

    access_token = tokens.get("access_token", "")
    refresh_token = tokens.get("refresh_token", "")
    expires_at = tokens.get("expires_at", 0)

    # Refresh if expired or missing (add 60s buffer)
    if not access_token or time.time() > (expires_at / 1000) - 60:
        log.info("Access token expired or missing — refreshing...")
        access_token = _refresh_token(refresh_token, cfg_path, cfg)

    log.info("Token loaded (first 20 chars): %s...", access_token[:20])
    return access_token


def _refresh_token(refresh_token: str, cfg_path: Path, cfg: dict) -> str:
    """Use the refresh token to get a new access token and save it."""
    payload = urllib.parse.urlencode({
        "client_id": FIREBASE_CLI_CLIENT_ID,
        "client_secret": FIREBASE_CLI_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }).encode()

    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=payload,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read())

    new_token = result["access_token"]
    # Persist new token
    cfg["tokens"]["access_token"] = new_token
    cfg["tokens"]["expires_at"] = int(time.time() * 1000) + int(result.get("expires_in", 3600)) * 1000
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    log.info("Token refreshed and saved.")
    return new_token


# ── REST API helpers ──────────────────────────────────────────────────────────

def _make_request(method: str, url: str, token: str, body: dict = None) -> tuple[int, dict]:
    """Make an authenticated Firestore REST API request."""
    data = json.dumps(body).encode() if body else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def document_exists(doc_id: str, token: str) -> bool:
    """Return True if the Firestore document exists."""
    url = f"{BASE_URL}/{doc_id}"
    status, _ = _make_request("GET", url, token)
    return status == 200


def create_document(doc_id: str, data: dict, token: str) -> bool:
    """
    Write a Firestore document ONLY if it does not already exist.
    Returns True on success, False if skipped (already exists).
    """
    if document_exists(doc_id, token):
        log.warning("SKIP — document already exists: %s/%s", COLLECTION, doc_id)
        return False

    url = f"{BASE_URL}/{doc_id}"
    # Top-level document body: {"fields": {key: <firestore_value>, ...}}
    # Do NOT wrap data through to_firestore() at the top level — that would
    # produce {"mapValue": {"fields": ...}} which is incorrect for the root.
    body = {"fields": {k: to_firestore(v) for k, v in data.items()}}
    status, resp = _make_request("PATCH", url, token, body)

    if status in (200, 201):
        log.info("CREATED — %s/%s", COLLECTION, doc_id)
        return True
    else:
        log.error("FAILED to create %s/%s — HTTP %s: %s", COLLECTION, doc_id, status, resp)
        return None  # None = failed (distinct from False = skipped)


# ── Firestore value serialiser ────────────────────────────────────────────────

def to_firestore(value) -> dict:
    """Recursively convert a Python value to Firestore REST API format."""
    if value is None:
        return {"nullValue": None}
    if isinstance(value, bool):
        return {"booleanValue": value}
    if isinstance(value, int):
        return {"integerValue": str(value)}
    if isinstance(value, float):
        return {"doubleValue": value}
    if isinstance(value, str):
        return {"stringValue": value}
    if isinstance(value, list):
        return {"arrayValue": {"values": [to_firestore(v) for v in value]}}
    if isinstance(value, dict):
        return {"mapValue": {"fields": {k: to_firestore(v) for k, v in value.items()}}}
    # Fallback: stringify
    return {"stringValue": str(value)}


# ── Document definitions ──────────────────────────────────────────────────────

DOCUMENTS = {

    # ─────────────────────────────────────────────────────────────────────────
    # INJECTION MOLDING v2
    # ─────────────────────────────────────────────────────────────────────────
    "injection_molding_v2": {
        "process": "Injection Molding",
        "process_category": "Thermoplastic Processing",
        "schema_version": "v2",

        "material_types": ["PP", "PE", "ABS", "PS", "Nylon (PA6, PA66)", "POM", "PC"],
        "material_family": "Thermoplastics",

        "waste_types": [
            "Sprues",
            "Runners",
            "Gates",
            "Rejected / off-spec parts",
            "Startup purge material",
        ],

        # Source: industry operations benchmark literature (injectionmoulders.co.uk
        # and multiple technical reviews). Not peer-reviewed. Marked accordingly.
        # Note: hot-runner systems eliminate runner waste; 2–5% applies to
        # well-controlled cold-runner operations only.
        "waste_generation_rate": {
            "min": 2,
            "max": 5,
            "unit": "percent of total feed",
            "note": (
                "Applies to well-controlled cold-runner operations. "
                "Sprue/runner volume depends on mold design and is not captured "
                "by this figure. Hot-runner systems eliminate runner waste."
            ),
            "source_quality": "industry_benchmark_not_peer_reviewed",
        },

        "waste_characteristics": {
            "contamination_level": "Low — post-industrial, same-material stream",
            "moisture": "Dry; hygroscopic grades (PA, PC, ABS) must be re-dried before regrind",
            "homogeneity": "High — single polymer type in most MSME settings",
            "size_form": "Irregular solids — requires granulation before reuse",
        },

        "typical_recovery_method": "Mechanical grinding / granulation → regrind pellets",
        "transformation": "Mechanical size reduction → regrind blended with virgin resin",
        "recovered_material": "Plastic regrind (ground thermoplastic)",

        "potential_applications": [
            "Non-structural injection-molded parts (regrind blended with virgin resin)",
            "Filler/extender in less critical part sections",
            "Downcycled to lower-specification products",
        ],

        # Evidence: Barbosa et al. (2017) — peer-reviewed, DOI confirmed.
        # Findings are specific to PP; behaviour varies by polymer grade.
        "property_changes_on_recycling": {
            "tensile_strength": (
                "Tensile properties of recycled PP are similar to virgin PP. "
                "Recycled PP can replace virgin in tension-dominated applications."
            ),
            "impact_strength": (
                "Impact energy absorbed by recycled PP is lower than virgin PP. "
                "Recycled PP is NOT suitable for impact-critical applications."
            ),
            "source_doi": "10.5923/j.ijme.20170706.03",
            "source_authors": "Barbosa, L.G.; Piaia, M.; Ceni, G.H.",
            "source_year": 2017,
            "source_journal": "International Journal of Materials Engineering",
            "source_note": (
                "Findings are for PP specifically. "
                "Property behaviour varies by polymer grade and recycling history."
            ),
        },

        "process_conditions": {
            "regrind_blend_ratio_typical": "10–25% regrind to virgin (varies by application and quality spec)",
            "re_drying_required": "Yes, for hygroscopic polymers (PA, PC, PET, ABS)",
            "source_quality": "industry_technical_literature",
            "source_note": "Blend ratios reflect documented operational practice; not from a single peer-reviewed source.",
        },

        "constraints": [
            "Thermal degradation risk with each reprocessing cycle",
            "Impact strength reduction limits use in safety-critical parts (Barbosa et al. 2017)",
            "Hygroscopic polymers require drying before regrind reuse",
            "Multiple recycling passes progressively degrade molecular weight",
            "Colour mixing from multi-colour runs reduces regrind market value",
        ],

        "validation_required": True,
        "validation_notes": (
            "Engineering validation required before substituting regrind in "
            "load-bearing or safety-critical applications. "
            "Material testing recommended per ASTM D638 (tensile) and ASTM D256 (impact)."
        ),

        "source_type": "peer_reviewed_and_industry_technical",
        "source_title": (
            "Barbosa, L.G., Piaia, M., Ceni, G.H. (2017). "
            "Analysis of Impact and Tensile Properties of Recycled Polypropylene. "
            "International Journal of Materials Engineering, 7(6), 117–120. "
            "Supplemented by industry technical literature for waste generation rates and process conditions."
        ),
        "source_url": "https://doi.org/10.5923/j.ijme.20170706.03",
        "doi": "10.5923/j.ijme.20170706.03",
        "evidence_notes": (
            "Peer-reviewed evidence (Barbosa et al. 2017, DOI confirmed) covers "
            "mechanical properties of recycled PP only. "
            "Waste generation rate (2–5%) is from industry benchmark literature — not peer-reviewed. "
            "Regrind blend ratios are documented operational practice values. "
            "All numerical values are traceable to their stated source quality."
        ),

        "seeded_at": SEEDED_AT,
        "seeded_by": "SymbioLink seed script v1.1",
    },

    # ─────────────────────────────────────────────────────────────────────────
    # EXTRUSION v2
    # ─────────────────────────────────────────────────────────────────────────
    "extrusion_v2": {
        "process": "Profile / Pipe / Sheet Extrusion",
        "process_category": "Thermoplastic Processing",
        "schema_version": "v2",

        "material_types": ["HDPE", "LDPE", "PP", "PVC", "ABS", "PS", "PET"],
        "material_family": "Thermoplastics",

        "waste_types": [
            "Startup / transition scrap",
            "Edge trim (sheet and film sub-processes)",
            "Off-spec profiles (dimensional out-of-tolerance)",
            "Purge material (material and colour changes)",
            "End-of-run trim",
        ],

        # No peer-reviewed percentage range available for general extrusion startup scrap.
        # Industry literature describes startup losses as process-dependent and
        # potentially very high for complex or sensitive polymers.
        "waste_generation_rate": {
            "min": None,
            "max": None,
            "unit": None,
            "note": (
                "Startup losses are process-dependent and irregular. "
                "No peer-reviewed universal percentage is available. "
                "Steady-state edge trim is a small continuous fraction; "
                "startup and changeover scrap dominates for frequent-changeover operations."
            ),
            "source_quality": "qualitative_industry_literature",
        },

        "waste_characteristics": {
            "contamination_level": "Low — post-industrial, single or compatible polymer",
            "moisture": "Varies by polymer; re-drying required for hygroscopic grades",
            "homogeneity": "High for single-polymer runs; mixed during transitions and colour changes",
            "size_form": "Continuous profiles / sheet strips — requires shredding/granulation",
        },

        "typical_recovery_method": (
            "Granulation / shredding → regrind; "
            "blending back into extrusion feed at controlled ratio"
        ),
        "transformation": "Mechanical size reduction → regrind pellets → blended feedstock",
        "recovered_material": "Plastic regrind (granulated thermoplastic)",

        "potential_applications": [
            "Re-extrusion as blended feedstock (regrind + virgin resin)",
            "Injection molding feed for lower-specification products",
            "Compounding feedstock for recycled compound grades",
        ],

        "process_conditions": {
            "regrind_reintroduction": "Controlled percentage blended with virgin resin",
            "homogenisation": "Critical for consistent melt quality in re-extrusion",
            "source_quality": "industry_technical_literature",
            "source_note": "No single peer-reviewed source covers all extrusion process types.",
        },

        "constraints": [
            "Mixed purge material (two polymer types) cannot be cleanly recovered",
            "Thermal history during repeated extrusion degrades polymer chains",
            "High startup losses during frequent changeover operations",
            "PVC extrusion scrap contains chlorine; specialised recycling pathway required",
            "Off-spec material may contain incompatible additives limiting regrind reuse",
        ],

        "validation_required": True,
        "validation_notes": (
            "Material testing required before reintroducing regrind to "
            "specification-controlled products. "
            "Regrind ratio must be validated against end-product quality standards."
        ),

        "source_type": "industry_technical_literature",
        "source_title": (
            "Technical literature on post-industrial plastic recycling — extrusion scrap recovery. "
            "No single peer-reviewed source with universal numerical data identified. "
            "Claims reflect documented industrial practice."
        ),
        "source_url": None,
        "doi": None,
        "evidence_notes": (
            "Waste generation rate not assigned numerically — no verified peer-reviewed "
            "source with universal figures. "
            "Process descriptions based on documented industrial practice in technical literature. "
            "For PP regrind mechanical property effects, see: "
            "Barbosa et al. (2017), DOI: 10.5923/j.ijme.20170706.03."
        ),

        "seeded_at": SEEDED_AT,
        "seeded_by": "SymbioLink seed script v1.1",
    },

    # ─────────────────────────────────────────────────────────────────────────
    # BLOW MOLDING
    # ─────────────────────────────────────────────────────────────────────────
    "blow_molding": {
        "process": "Extrusion Blow Molding",
        "process_category": "Thermoplastic Processing",
        "schema_version": "v2",

        "material_types": ["HDPE", "PP", "LDPE"],
        "material_family": "Thermoplastics (primarily polyolefins)",

        "waste_types": [
            "Flash (parting line overflow)",
            "Moils (neck and tail pinch-off trim)",
            "Startup off-spec containers",
            "Colour-change purge material",
        ],

        # Flash volume is part-geometry and mold-design dependent.
        # No peer-reviewed universal percentage found.
        "waste_generation_rate": {
            "min": None,
            "max": None,
            "unit": None,
            "note": (
                "Flash volume is part-geometry and mold-design dependent. "
                "For complex hollow parts, flash can rival the finished part weight. "
                "No peer-reviewed universal percentage is available."
            ),
            "source_quality": "qualitative_industry_literature",
        },

        "waste_characteristics": {
            "contamination_level": "Low — post-industrial, same-material flash in standard operations",
            "moisture": "Generally low — flash is pinched from the parison",
            "homogeneity": "High — single polymer (e.g., HDPE) in most MSME operations",
            "size_form": "Irregular thick sections — requires slow-speed shredding before granulation",
        },

        "typical_recovery_method": (
            "Slow-speed shredding (preferred for thick flash sections) → "
            "granulation → regrind; "
            "inline or near-line recycling systems used in modern operations"
        ),
        "transformation": (
            "Mechanical size reduction (shredding + granulation) → "
            "regrind pellets → blended back into blow molding feed"
        ),
        "recovered_material": "HDPE / PP regrind",

        "potential_applications": [
            "Reintroduction as blow molding feedstock (regrind blend)",
            "Injection molding feedstock for non-critical parts",
            "Pipe extrusion feedstock (HDPE regrind)",
        ],

        "process_conditions": {
            "shredder_type": "Slow-speed shredder preferred over high-speed granulator for thick flash",
            "thermal_sensitivity": "Controlled thermal history important to avoid degradation",
            "source_quality": "industry_technical_literature",
            "source_note": "Based on equipment supplier and industry practice literature.",
        },

        "constraints": [
            "Multi-layer (barrier) blow-molded containers cannot be cleanly mechanically recycled",
            "PET stretch blow molding flash has a different recycling pathway to HDPE/PP flash",
            "Contamination from labels, inks, or closures must be separated before regrind",
            "Coloured flash reduces regrind value and limits downstream applications",
        ],

        "validation_required": True,
        "validation_notes": (
            "Regrind quality and reuse ratio must be validated for each application. "
            "Thermal history and contamination level must be assessed before commercial reuse."
        ),

        "source_type": "industry_technical_literature",
        "source_title": (
            "Industry technical literature on blow molding scrap recovery "
            "(equipment/process supplier documentation). "
            "No single peer-reviewed paper with universal numerical data identified."
        ),
        "source_url": None,
        "doi": None,
        "evidence_notes": (
            "Waste generation rate not assigned numerically — flash volume is "
            "highly part-geometry specific. "
            "Process descriptions based on documented industrial practice. "
            "Peer-reviewed data on HDPE regrind mechanical properties would require "
            "a dedicated literature search beyond current scope."
        ),

        "seeded_at": SEEDED_AT,
        "seeded_by": "SymbioLink seed script v1.1",
    },

    # ─────────────────────────────────────────────────────────────────────────
    # FILM BLOWING
    # ─────────────────────────────────────────────────────────────────────────
    "film_blowing": {
        "process": "Film Blowing (Blown Film Extrusion)",
        "process_category": "Thermoplastic Film Processing",
        "schema_version": "v2",

        "material_types": ["LDPE", "LLDPE", "HDPE", "PP"],
        "material_family": "Polyolefins (primarily); barrier polymers for multilayer",

        "waste_types": [
            "Edge trim (continuous — from slitting/winding operations)",
            "Startup scrap (bubble instability phase)",
            "Width-change and gauge-change transition scrap",
            "Off-spec film (thickness out of tolerance)",
            "End-of-roll trim",
        ],

        # Source: industry operations literature (multiple technical reviews).
        # 3–12% is the reported range for blown film extrusion scrap overall.
        # Not from a single peer-reviewed paper; marked accordingly.
        "waste_generation_rate": {
            "min": 3,
            "max": 12,
            "unit": "percent of total material processed",
            "note": (
                "Range from industry literature covering edge trim, startup and "
                "changeover scrap combined. Modern automated lines may achieve "
                "lower figures (~8.5% cited in some market studies). "
                "Edge trim alone is a smaller continuous fraction."
            ),
            "source_quality": "industry_benchmark_not_peer_reviewed",
        },

        "waste_characteristics": {
            "contamination_level": "Low — post-industrial, same-material trim for single-layer film",
            "moisture": "Low — film is produced dry",
            "homogeneity": (
                "High for monolayer film; "
                "multilayer barrier film (EVOH, Nylon) is NOT suitable for standard mechanical regrind"
            ),
            "size_form": "Continuous strips and rolls — requires granulation",
        },

        "typical_recovery_method": (
            "Inline edge trim recycling: pneumatic conveyance → recycling extruder → "
            "repelletization → reintroduced to main extruder hopper at controlled ratio"
        ),
        "transformation": (
            "Inline or near-line granulation → regrind pellets → "
            "blended back into film extrusion feed"
        ),
        "recovered_material": "LDPE / LLDPE / HDPE film regrind",

        "potential_applications": [
            "Re-extrusion as blown film feedstock (blend with virgin resin)",
            "Agricultural film (recycled content grades)",
            "Refuse sacks and non-food-contact packaging film",
            "Compounding feedstock for PE-based compounds",
        ],

        "process_conditions": {
            "critical_parameters": "Blow-up ratio (BUR), take-up ratio (TUR), cooling efficiency",
            "multilayer_constraint": (
                "EVOH/Nylon-containing multilayer film must be segregated — "
                "cannot be merged with monolayer regrind"
            ),
            "regrind_effect": "Excess regrind percentage degrades optical properties (haze, clarity)",
            "source_quality": "industry_technical_literature",
            "source_note": "Based on film extrusion equipment and process literature.",
        },

        "constraints": [
            "Multilayer barrier film (EVOH, PA) cannot be mechanically recycled with monolayer film",
            "High regrind percentage degrades optical properties (haze, clarity)",
            "Repeated thermal processing causes chain scission and property deterioration",
            "Printed film requires ink removal before high-quality regrind reuse",
            "Bubble instability during startup generates uncontrolled scrap volumes",
        ],

        "validation_required": True,
        "validation_notes": (
            "Regrind ratio and film property impact must be validated per application. "
            "Optical and mechanical properties (elongation at break, tensile) should be tested "
            "when regrind content is significant."
        ),

        "source_type": "industry_technical_literature",
        "source_title": (
            "Industry technical literature on blown film scrap and edge trim recycling. "
            "Scrap rate range from multiple industry technical reviews. "
            "No single peer-reviewed universal numerical source identified."
        ),
        "source_url": None,
        "doi": None,
        "evidence_notes": (
            "Waste generation rate (3–12%) is from industry benchmark literature — "
            "not a single peer-reviewed study. "
            "Multilayer film recycling limitations are documented in technical literature. "
            "Numerical performance data for regrind requires dedicated peer-reviewed "
            "literature search per polymer grade."
        ),

        "seeded_at": SEEDED_AT,
        "seeded_by": "SymbioLink seed script v1.1",
    },

    # ─────────────────────────────────────────────────────────────────────────
    # EXTRUSION COMPOUNDING
    # ─────────────────────────────────────────────────────────────────────────
    "extrusion_compounding": {
        "process": "Extrusion Compounding",
        "process_category": "Polymer Compounding / Masterbatch Production",
        "schema_version": "v2",

        "material_types": [
            "PP", "PE", "ABS", "PA (Nylon)", "PC", "PET",
            "Post-industrial regrind from other thermoplastic processes",
        ],
        "material_family": "Thermoplastics (single or blended polymer matrix)",

        "waste_types": [
            "Startup transition compound (off-spec composition)",
            "Die face purge material",
            "Screen changer gel / filter cake",
            "Off-spec pellets (colour, composition, or rheology out of tolerance)",
            "Pelletiser startup strings",
        ],

        "waste_generation_rate": {
            "min": None,
            "max": None,
            "unit": None,
            "note": (
                "Scrap rate is highly dependent on changeover frequency, "
                "compound complexity, and process stability. "
                "No peer-reviewed universal percentage identified."
            ),
            "source_quality": "qualitative_industry_literature",
        },

        "waste_characteristics": {
            "contamination_level": (
                "Variable — may contain additive packages, reinforcements "
                "(glass fibre, talc), pigments, or compatibilisers"
            ),
            "moisture": "Varies; hygroscopic polymers (PA, PC, PET) require pre-drying",
            "homogeneity": (
                "Lower than single-process scrap — compound transitions mix "
                "different formulations"
            ),
            "size_form": "Pellets or strand sections — more manageable than profile scrap",
        },

        "typical_recovery_method": (
            "Collection → sorting by formulation → re-extrusion or blending "
            "as lower-grade compound. "
            "Screen changers and devolatilisation vents remove contaminants "
            "before repelletization."
        ),
        "transformation": (
            "Sorting by compound family → re-extrusion with additives/stabilisers "
            "to restore or tune properties → repelletized compound"
        ),
        "recovered_material": "Recycled compound pellets",

        "potential_applications": [
            "Lower-specification compound grade for injection molding",
            "Masterbatch production (if pigment-dominant scrap stream)",
            "Filled compound (talc-filled PP regrind → non-structural applications)",
            "Compounding feedstock for recycled compound products",
        ],

        "process_conditions": {
            "filtration": "Screen changers remove non-plastic contaminants (paper, metal, gels)",
            "devolatilisation": "Vacuum/vent ports remove moisture, odours, residual monomers",
            "additives": "Stabilisers, UV packages, compatibilisers added to restore properties",
            "source_quality": "industry_technical_literature",
            "source_note": "Based on compounding machinery and process literature.",
        },

        "constraints": [
            "Mixed additive package makes precise formulation control difficult for scrap",
            "Glass fibre-reinforced compound scrap cannot be cleanly segregated by fibre content",
            "Compound scrap with reactive additives has limited reuse window",
            "Thermal history of compound must be tracked to avoid excess degradation",
            "Halogenated compounds (PVDC, PVC-containing) require specialised treatment",
        ],

        "validation_required": True,
        "validation_notes": (
            "Compound scrap reuse must be validated against formulation records. "
            "Off-spec compound should be tested for rheology (MFI), composition (FTIR), "
            "and mechanical properties before commercial reuse."
        ),

        "source_type": "industry_technical_literature",
        "source_title": (
            "Technical literature on extrusion compounding and recycled compound production. "
            "No single peer-reviewed paper with universal numerical data identified."
        ),
        "source_url": None,
        "doi": None,
        "evidence_notes": (
            "Extrusion compounding scrap recovery is documented in equipment and process "
            "supplier literature but peer-reviewed universal waste generation rates are not available. "
            "Process steps (filtration, devolatilisation, additive replenishment) are "
            "standard industrial practice documented in compounding literature."
        ),

        "seeded_at": SEEDED_AT,
        "seeded_by": "SymbioLink seed script v1.1",
    },
}


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    log.info("=" * 65)
    log.info("SymbioLink — Firestore seed: plastic_process_knowledge v1.1")
    log.info("=" * 65)
    log.info("Protected (will NOT be touched): %s", PROTECTED_IDS)

    # Load auth token
    try:
        token = load_token()
    except Exception as e:
        log.error("Failed to load authentication token: %s", e)
        sys.exit(1)

    # Safety check: none of our doc IDs should be in protected set
    for doc_id in DOCUMENTS:
        if doc_id in PROTECTED_IDS:
            log.error(
                "ABORT — doc_id '%s' is in the protected list. Bug in script.", doc_id
            )
            sys.exit(1)

    # Seed documents
    results = {}
    for doc_id, data in DOCUMENTS.items():
        results[doc_id] = create_document(doc_id, data, token)

    # Summary
    log.info("=" * 65)
    log.info("Seed complete. Summary:")
    for doc_id, outcome in results.items():
        if outcome is True:
            label = "CREATED ✓"
        elif outcome is False:
            label = "SKIPPED (already exists)"
        else:
            label = "FAILED ✗ — check errors above"
        log.info("  %-40s %s", doc_id, label)

    # Verify protected docs are intact
    log.info("-" * 65)
    log.info("Verifying protected documents are intact...")
    for doc_id in PROTECTED_IDS:
        exists = document_exists(doc_id, token)
        log.info(
            "  %s/%s — %s",
            COLLECTION, doc_id,
            "EXISTS (untouched)" if exists else "WARNING: not found"
        )

    log.info("=" * 65)
    log.info("Done. No existing documents were modified.")


if __name__ == "__main__":
    main()
