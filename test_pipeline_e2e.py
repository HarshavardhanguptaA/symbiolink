"""
Test: End-to-End Evidence Research Pipeline
===========================================
Runs the standalone pipeline for:
  1. PP / Injection Molding / Sprues, runners and rejected parts
  2. HDPE / Extrusion
  3. PET / Blow Molding

Prints generated queries, candidate stats, and extraction results per paper.
"""
import sys
import io
import json
import logging

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="[%(levelname)s] %(name)s: %(message)s")

from backend.app.services.evidence_pipeline import research_manufacturing_context

sep = "=" * 70

def run_pipeline_test(industry: str, process: str, material: str, waste_type: str):
    print(f"\n{sep}")
    print(f"TEST: {material} / {process} / {waste_type}")
    print(sep)

    profile = {
        "industry": industry,
        "process": process,
        "material": material,
        "waste_type": waste_type,
    }

    result = research_manufacturing_context(profile)

    print(f"\n{'─'*30} RESULT STATUS {'─'*25}")
    print(f"  Status: {result['status']}")

    print(f"\n{'─'*30} QUERIES {'─'*31}")
    queries = result.get("queries", [])
    print(f"  Generated {len(queries)} queries:")
    for i, q in enumerate(queries, 1):
        print(f"    {i}. {q}")

    # For accurate candidate counts we can check the logs, but from result we have:
    papers = result.get("papers", [])
    print(f"\n{'─'*30} PAPERS {'─'*32}")
    print(f"  Selected papers after domain filtering: {len(papers)}")

    for i, p in enumerate(papers, 1):
        print(f"\n  {'─'*4} Paper {i} {'─'*55}")
        print(f"  SOURCE: {p['title']} ({p['year']})")
        print(f"  DOI: {p['doi']}")
        
        has_error = p.get('extraction_error') is not None
        if has_error:
            print(f"  EXTRACTION ERROR: {p['extraction_error']}")
        
        raw = p.get('raw_extraction')
        if raw:
            print("\n  RAW EXTRACTION:")
            print(json.dumps(raw, indent=4))
        
        norm = p.get('normalized_extraction')
        if norm:
            print("\n  NORMALIZED EXTRACTION:")
            print(json.dumps(norm, indent=4))
        
        flags = p.get('normalization_flags')
        if flags:
            print("\n  NORMALIZATION FLAGS:")
            for f in flags:
                print(f"    [{f['action']}] {f['field']}: {f['reason']}")

print(f"\n{sep}")
print("EVIDENCE PIPELINE END-TO-END TEST")
print(sep)

run_pipeline_test("Plastic Manufacturing", "Injection Molding", "PP", "Sprues, runners and rejected parts")
run_pipeline_test("Plastic Manufacturing", "Extrusion", "HDPE", "")
run_pipeline_test("Plastic Manufacturing", "Blow Molding", "PET", "")
