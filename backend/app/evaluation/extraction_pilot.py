"""Run the small public-paper evaluation against the existing local extractor."""

import json
from pathlib import Path
from time import perf_counter

from app.services.evidence_extractor import MODEL, extract_evidence
from app.services.evidence_normalizer import normalize_evidence


CASES = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "evaluation"
    / "pp_extraction_pilot.json"
)


def main() -> int:
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    failed = False
    for case in cases:
        started = perf_counter()
        result = extract_evidence(
            material="PP",
            process="injection molding",
            waste_type="sprues and runners",
            evidence_text=case["text"],
        )
        raw = result["parsed_json"]
        normalized = None
        if raw is not None:
            normalized = normalize_evidence(raw, case["text"])["normalized_extraction"]
        failed |= result["error"] is not None
        print(
            json.dumps(
                {
                    **case,
                    "model": MODEL,
                    "elapsed_seconds": round(perf_counter() - started, 2),
                    "error": result["error"],
                    "model_selection": result["raw_content"],
                    "extraction": raw,
                    "normalized_extraction": normalized,
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
