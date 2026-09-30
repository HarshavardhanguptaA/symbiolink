"""
Test: Evidence Extractor — Structured Output via Ollama /api/chat
=================================================================
Tests qwen3:4b-instruct with JSON schema enforcement through
the Ollama "format" parameter and Pydantic validation.
"""
import sys
import io
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)

from backend.app.services.evidence_extractor import extract_evidence, EvidenceExtraction

EVIDENCE_TEXT = (
    "The present study investigates the impact and tensile properties of "
    "recycled polypropylene (PP) obtained from injection molding sprues and "
    "runners. Virgin PP and recycled PP were prepared using different "
    "blending ratios. The mechanical properties of the samples were "
    "evaluated using a universal testing machine. The results show that the "
    "tensile strength and elongation at break of recycled PP decreased with "
    "increasing recycled content, while the impact strength showed a "
    "significant reduction. The tensile properties of the recycled PP were "
    "found to be acceptable for general structural applications, whereas the "
    "impact properties were found to be insufficient for applications "
    "requiring high impact resistance. The study concludes that recycled PP "
    "can be used in applications where tensile strength is the primary "
    "concern, but not for applications requiring high impact resistance."
)

sep = "=" * 70


def main():
    print(sep)
    print("STRUCTURED OUTPUT TEST — qwen3:4b-instruct via /api/chat")
    print(sep)

    # Show the JSON schema being sent
    schema = EvidenceExtraction.model_json_schema()
    print(f"\nJSON Schema sent via 'format' parameter:")
    print(json.dumps(schema, indent=2))

    print(f"\n{sep}")
    print("Calling Ollama /api/chat with structured output...")
    print(sep)

    result = extract_evidence(
        material="PP",
        process="Injection Molding",
        waste_type="Sprues, runners and rejected parts",
        evidence_text=EVIDENCE_TEXT
    )

    # 1. HTTP status
    print(f"\n1. HTTP Status: {result['http_status']}")

    # 2. Raw response.message.content
    print(f"\n2. Raw response.message.content:")
    print(result["raw_content"])

    # 3. Pydantic parsed object
    print(f"\n3. Pydantic parsed object:")
    if result["parsed"]:
        print(repr(result["parsed"]))
    else:
        print(f"FAILED: {result['error']}")

    # 4. Parsed JSON
    print(f"\n4. Parsed JSON:")
    if result["parsed_json"]:
        print(json.dumps(result["parsed_json"], indent=2))
    else:
        print(f"FAILED: {result['error']}")

    # Quick validation summary
    print(f"\n{sep}")
    print("VALIDATION SUMMARY")
    print(sep)

    if not result["parsed_json"]:
        print("FAIL — could not parse structured output")
        return

    p = result["parsed_json"]
    checks = []

    # material
    if p.get("material") and "pp" in p["material"].lower():
        checks.append(("material", "PASS", p["material"]))
    else:
        checks.append(("material", "FAIL", p.get("material")))

    # waste
    if p.get("waste") and "sprues" in p["waste"].lower():
        checks.append(("waste", "PASS", p["waste"]))
    else:
        checks.append(("waste", "FAIL", p.get("waste")))

    # treatment should be null
    if p.get("treatment") is None:
        checks.append(("treatment", "PASS", "null"))
    else:
        checks.append(("treatment", "WARN", p.get("treatment")))

    # transformation
    if p.get("transformation") and "blend" in p["transformation"].lower():
        checks.append(("transformation", "PASS", p["transformation"]))
    elif p.get("transformation"):
        checks.append(("transformation", "PARTIAL", p["transformation"]))
    else:
        checks.append(("transformation", "FAIL", None))

    # output_material
    if p.get("output_material") and "recycled" in p["output_material"].lower():
        checks.append(("output_material", "PASS", p["output_material"]))
    else:
        checks.append(("output_material", "FAIL", p.get("output_material")))

    # application
    if p.get("application") and "tensile" in p["application"].lower():
        checks.append(("application", "PASS", p["application"]))
    else:
        checks.append(("application", "FAIL", p.get("application")))

    # property_changes
    pc = p.get("property_changes") or {}
    if len(pc) >= 2:
        checks.append(("property_changes", "PASS", f"{len(pc)} properties"))
    else:
        checks.append(("property_changes", "FAIL", f"{len(pc)} properties"))

    # constraints
    cons = p.get("constraints") or []
    if len(cons) >= 1 and any("impact" in c.lower() for c in cons):
        checks.append(("constraints", "PASS", f"{len(cons)} constraint(s)"))
    else:
        checks.append(("constraints", "FAIL", f"{len(cons)} constraint(s)"))

    # "not specified" check
    all_vals = json.dumps(p).lower()
    if "not specified" in all_vals:
        checks.append(("null_rule", "FAIL", "Found 'not specified' in output"))
    else:
        checks.append(("null_rule", "PASS", "No 'not specified' strings"))

    for field, status, detail in checks:
        icon = "✓" if status == "PASS" else ("~" if status in ("PARTIAL", "WARN") else "✗")
        print(f"  {icon} {field}: {status} — {detail}")

    passes = sum(1 for _, s, _ in checks if s == "PASS")
    total = len(checks)
    print(f"\n  {passes}/{total} checks passed")

    print(f"\n{sep}")
    print("TEST COMPLETE")
    print(sep)


if __name__ == "__main__":
    main()
