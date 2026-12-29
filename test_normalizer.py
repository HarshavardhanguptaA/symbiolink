"""
Tests: evidence_normalizer.py — 4 cases
========================================
For each case prints:
  1. Raw extraction (unchanged input)
  2. Normalized extraction
  3. Normalization flags

Cases:
  1. PP injection molding sprues/runners (spec example)
  2. Explicit washing + reprocessing
  3. Explicit re-extrusion transformation
  4. No transformation stated — characterization only
"""
import sys
import io
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)

import re as _re

_POS = _re.compile(
    r"\b(suitable|can be used|acceptable|recommended|primary concern)\b",
    _re.IGNORECASE,
)
_NEG = _re.compile(
    r"\b(not suitable|cannot|insufficient|not for)\b",
    _re.IGNORECASE,
)

def _is_pure_positive(text: str) -> bool:
    return bool(_POS.search(text)) and not bool(_NEG.search(text))

from backend.app.services.evidence_normalizer import normalize_evidence

sep = "=" * 70
pass_count = 0
fail_count = 0


def check(label: str, condition: bool, detail: str = ""):
    global pass_count, fail_count
    icon = "✓" if condition else "✗"
    status = "PASS" if condition else "FAIL"
    suffix = f" — {detail}" if detail else ""
    print(f"  {icon} {label}: {status}{suffix}")
    if condition:
        pass_count += 1
    else:
        fail_count += 1


def print_result(result: dict):
    print("\n── Raw extraction:")
    print(json.dumps(result["raw_extraction"], indent=2))
    print("\n── Normalized extraction:")
    print(json.dumps(result["normalized_extraction"], indent=2))
    print("\n── Normalization flags:")
    for f in result["normalization_flags"]:
        print(f"  [{f['action']}] {f['field']}: {f['reason']}")


# ── CASE 1: PP sprues/runners — exact spec example ────────────────────────────

print(sep)
print("CASE 1 — PP Injection Molding Sprues/Runners")
print(sep)

raw_1 = {
    "material": "recycled polypropylene",
    "waste": "injection molding sprues and runners",
    "treatment": "blending with virgin PP",
    "transformation": "mechanical properties evaluation",
    "output_material": "recycled polypropylene",
    "application": "general structural applications (tensile strength)",
    "property_changes": {
        "tensile strength": "decreased with increasing recycled content",
        "elongation at break": "decreased with increasing recycled content",
        "impact strength": "significant reduction",
        "tensile properties": "acceptable for general structural applications",
        "impact properties": "insufficient for applications requiring high impact resistance",
    },
    "constraints": [
        "recycled PP can be used in applications where tensile strength is the primary concern",
        "recycled PP cannot be used for applications requiring high impact resistance",
    ],
}

evidence_1 = (
    "The present study investigates the impact and tensile properties of recycled "
    "polypropylene (PP) obtained from injection molding sprues and runners. Virgin PP "
    "and recycled PP were prepared using different blending ratios. The mechanical "
    "properties of the samples were evaluated using a universal testing machine. "
    "The results show that the tensile strength and elongation at break of recycled PP "
    "decreased with increasing recycled content, while the impact strength showed a "
    "significant reduction. The tensile properties were found acceptable for general "
    "structural applications. The impact properties were insufficient for applications "
    "requiring high impact resistance."
)

result_1 = normalize_evidence(raw_1, evidence_1)
norm_1 = result_1["normalized_extraction"]
print_result(result_1)

print("\n── Validation:")
check("raw_extraction unchanged", result_1["raw_extraction"] == raw_1)
check("material → PP", norm_1.get("material") == "PP")
check("treatment → null", norm_1.get("treatment") is None)
check(
    "transformation contains blending (from evidence or treatment)",
    norm_1.get("transformation") is not None and "blend" in (norm_1["transformation"] or "").lower(),
    str(norm_1.get("transformation"))
)
check("output_material → Recycled PP", norm_1.get("output_material") == "Recycled PP")
pc1 = norm_1.get("property_changes") or {}
check("property_changes ≥ 3 entries", len(pc1) >= 3, str(list(pc1.keys())))
check("property_changes keys are snake_case", all("_" in k or " " not in k for k in pc1))
check("property_changes excludes application-fitness entries",
      "tensile_properties" not in pc1 and "impact_properties" not in pc1)
cons1 = norm_1.get("constraints") or []
check("constraints has high-impact restriction", any("impact" in c.lower() for c in cons1))
check("constraints excludes pure positive statements",
      not any(_is_pure_positive(c) for c in cons1))
check("no 'not specified' in output", "not specified" not in json.dumps(norm_1).lower())


# ── CASE 2: Explicit washing + reprocessing ───────────────────────────────────

print(f"\n{sep}")
print("CASE 2 — Explicit washing/drying + reprocessing")
print(sep)

raw_2 = {
    "material": "PP",
    "waste": "post-consumer PP packaging",
    "treatment": "washed with detergent solution and dried at 80°C for 4 hours",
    "transformation": "reprocessing through extrusion",
    "output_material": "recycled PP",
    "application": "packaging applications",
    "property_changes": {"melt flow index": "increased after recycling"},
    "constraints": [],
}

evidence_2 = (
    "Post-consumer PP packaging waste was washed with detergent solution and dried "
    "at 80°C for 4 hours. The cleaned material was then reprocessed through extrusion "
    "to produce recycled PP pellets. Melt flow index increased after recycling."
)

result_2 = normalize_evidence(raw_2, evidence_2)
norm_2 = result_2["normalized_extraction"]
print_result(result_2)

print("\n── Validation:")
check("raw_extraction unchanged", result_2["raw_extraction"] == raw_2)
check("material remains PP", norm_2.get("material") == "PP")
check("treatment preserved (washing/drying)",
      norm_2.get("treatment") is not None and "wash" in (norm_2["treatment"] or "").lower())
check("transformation preserved (reprocessing/extrusion)",
      norm_2.get("transformation") is not None and
      any(kw in (norm_2["transformation"] or "").lower() for kw in ["extrusi", "reprocess"]))
check("output_material → Recycled PP", norm_2.get("output_material") == "Recycled PP")


# ── CASE 3: Explicit re-extrusion, no treatment ───────────────────────────────

print(f"\n{sep}")
print("CASE 3 — Re-extrusion transformation, no treatment")
print(sep)

raw_3 = {
    "material": "polypropylene",
    "waste": "industrial PP offcuts",
    "treatment": None,
    "transformation": "re-extrusion through a twin-screw extruder",
    "output_material": "rPP",
    "application": None,
    "property_changes": {
        "molecular weight": "reduced after extrusion",
        "melt viscosity": "decreased",
    },
    "constraints": ["Not suitable for food-contact applications"],
}

evidence_3 = (
    "Industrial PP offcuts were re-extruded through a twin-screw extruder to produce "
    "recycled PP (rPP) pellets. Molecular weight was reduced after extrusion. "
    "Melt viscosity decreased. The material is not suitable for food-contact applications."
)

result_3 = normalize_evidence(raw_3, evidence_3)
norm_3 = result_3["normalized_extraction"]
print_result(result_3)

print("\n── Validation:")
check("raw_extraction unchanged", result_3["raw_extraction"] == raw_3)
check("material → PP", norm_3.get("material") == "PP")
check("treatment remains null", norm_3.get("treatment") is None)
check("transformation preserved (re-extrusion)",
      norm_3.get("transformation") is not None and
      "extrusi" in (norm_3["transformation"] or "").lower())
check("output_material → Recycled PP", norm_3.get("output_material") == "Recycled PP")
check("constraints preserved", len(norm_3.get("constraints") or []) >= 1)


# ── CASE 4: No transformation — only characterization ────────────────────────

print(f"\n{sep}")
print("CASE 4 — No transformation stated; only characterization")
print(sep)

raw_4 = {
    "material": "Polypropylene (PP)",
    "waste": None,
    "treatment": None,
    "transformation": "tensile testing and impact testing",
    "output_material": None,
    "application": "automotive parts",
    "property_changes": {
        "tensile strength": "30 MPa",
        "elongation at break": "12%",
    },
    "constraints": [],
}

# Evidence has NO actual transformation operation
evidence_4 = (
    "Samples of polypropylene were subjected to tensile testing and impact testing "
    "using standard ASTM methods. Tensile strength was 30 MPa and elongation at break "
    "was 12%. The material is used in automotive parts."
)

result_4 = normalize_evidence(raw_4, evidence_4)
norm_4 = result_4["normalized_extraction"]
print_result(result_4)

print("\n── Validation:")
check("raw_extraction unchanged", result_4["raw_extraction"] == raw_4)
check("material → PP", norm_4.get("material") == "PP")
check("transformation → null (no real operation in evidence)",
      norm_4.get("transformation") is None, str(norm_4.get("transformation")))
check("output_material remains null", norm_4.get("output_material") is None)
check("application preserved", norm_4.get("application") is not None)



# ── Summary ───────────────────────────────────────────────────────────────────

print(f"\n{sep}")
print("SUMMARY")
print(sep)
total = pass_count + fail_count
print(f"  {pass_count}/{total} checks passed")
if fail_count == 0:
    print("  ALL TESTS PASSED")
else:
    print(f"  {fail_count} FAILURE(S)")
print(sep)
raise SystemExit(bool(fail_count))
