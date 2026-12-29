"""Print regenerated drafts from the curated public paper passages."""

import json
import sys

from app.models.paper_draft import PaperDraft
from app.services.evidence_extractor import MODEL, extract_evidence
from app.services.paper_reviews import load_paper_drafts


LABELS = {
    "material": "Material studied",
    "waste": "Waste origin",
    "treatment": "Preparation",
    "transformation": "Reprocessing",
    "output_material": "Recovered form",
    "application": "End use",
}


def regenerate_drafts() -> list[PaperDraft]:
    updated = []
    for draft in load_paper_drafts():
        result = extract_evidence("", "", "", draft.passage)
        extraction = result["parsed_json"]
        if extraction is None:
            raise RuntimeError(f"{draft.id}: {result['error']}")
        findings = [
            {"label": label, "excerpt": extraction[field]}
            for field, label in LABELS.items()
            if extraction[field]
        ]
        findings.extend(
            {"label": name[0].upper() + name[1:], "excerpt": sentence}
            for name, sentence in (extraction["property_changes"] or {}).items()
        )
        findings.extend(
            {"label": f"Limitation {i}", "excerpt": sentence}
            for i, sentence in enumerate(extraction["constraints"], 1)
        )
        record = draft.model_dump(mode="json", exclude={"revision"})
        record.update(model=MODEL, findings=findings)
        updated.append(PaperDraft.model_validate_json(json.dumps(record)))
    return updated


def main() -> int:
    try:
        updated = regenerate_drafts()
    except (OSError, ValueError, RuntimeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(json.dumps(
        [draft.model_dump(mode="json", exclude={"revision"}) for draft in updated],
        indent=2,
        ensure_ascii=False,
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
