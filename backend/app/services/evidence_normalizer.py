"""
SymbioLink — Evidence Normalizer
=================================
Deterministic post-processing layer applied after Qwen structured extraction.

Accepts:
  - raw_extraction : dict  (validated Qwen output — never modified)
  - evidence_text  : str | None  (original abstract — used as authority)

Returns:
  {
    "raw_extraction": {...},
    "normalized_extraction": {...},
    "normalization_flags": [...]
  }

Rules applied (in order):
  1. Canonical material names
  2. Treatment vs. transformation disambiguation
  3. Testing/characterization is NOT transformation — use evidence_text to find real op
  4. Output material normalization
  5. Application vs. constraint separation
  6. Property changes — snake_case keys, remove application-fitness statements
  7. No fabrication — never invent unsupported facts
"""

import re
import copy
from typing import Any

from ..models.paper_draft import passage_sentences


# ── Canonical material lookup ──────────────────────────────────────────────────

_MATERIAL_CANONICAL: dict[str, str] = {
    "pp": "PP",
    "polypropylene": "PP",
    "rpp": "PP",
    "r-pp": "PP",
    "recycled pp": "PP",
    "recycled polypropylene": "PP",
    "recycled polypropylene (pp)": "PP",
    "polypropylene (pp)": "PP",
    "pe": "PE",
    "polyethylene": "PE",
    "hdpe": "HDPE",
    "high-density polyethylene": "HDPE",
    "ldpe": "LDPE",
    "lldpe": "LLDPE",
    "pet": "PET",
    "polyethylene terephthalate": "PET",
    "abs": "ABS",
    "ps": "PS",
    "polystyrene": "PS",
    "pvc": "PVC",
    "polyvinyl chloride": "PVC",
    "pa": "PA",
    "polyamide": "PA",
    "nylon": "PA",
    "pc": "PC",
    "polycarbonate": "PC",
    "pu": "PU",
    "polyurethane": "PU",
}

_OUTPUT_MATERIAL_CANONICAL: dict[str, str] = {
    "recycled pp": "Recycled PP",
    "recycled polypropylene": "Recycled PP",
    "recycled polypropylene (pp)": "Recycled PP",
    "rpp": "Recycled PP",
    "r-pp": "Recycled PP",
    "recycled pe": "Recycled PE",
    "recycled polyethylene": "Recycled PE",
    "recycled pet": "Recycled PET",
    "recycled abs": "Recycled ABS",
    "recycled ps": "Recycled PS",
    "recycled pvc": "Recycled PVC",
    "recycled pa": "Recycled PA",
    "recycled pc": "Recycled PC",
    "recycled pu": "Recycled PU",
    "recycled polyurethane": "Recycled PU",
}


# ── Compiled patterns ─────────────────────────────────────────────────────────

# Operations that are pre-processing (treatment)
_TREATMENT_KW = re.compile(
    r"\b(wash|clean|dry|dried|sort|shred|grind|filter|screen|siev)\w*",
    re.IGNORECASE,
)

# Operations that convert/reprocess material (transformation)
_TRANSFORM_KW = re.compile(
    r"\b(blend|reprocess|remelt|re-extrude|re-extru|extrude|extrus|compound|"
    r"pelletiz|granulat|remanufactur|inject|mold|mould|press|mix|melt)\w*",
    re.IGNORECASE,
)

# Testing / characterization — NOT a transformation
_CHAR_PATTERNS = re.compile(
    r"\b(tensile test|impact test|mechanical test|"
    r"mechanical propert(?:y|ies)|propert(?:y|ies) test|propert(?:y|ies) eval|"
    r"characteriz|microscop|spectroscop|XRD|DSC|TGA|SEM|FTIR|rheolog|"
    r"melt flow|melt index|universal testing machine|UTM)\w*",
    re.IGNORECASE,
)

# Negative suitability words (belong in constraints)
_NEGATIVE_KW = re.compile(
    r"\b(not suitable|cannot|insufficient|not for|avoid|not recommended|"
    r"should not|must not|limited|restrict|prohibit|unsuitable|not appropriate)\b",
    re.IGNORECASE,
)

# Positive suitability words (belong in application)
_POSITIVE_KW = re.compile(
    r"\b(suitable|can be used|applicable|recommended|acceptable|appropriate|"
    r"where .{0,30}? is the primary concern)\b",
    re.IGNORECASE,
)

# Words indicating application fitness (not a property change)
_APPLICATION_FITNESS = re.compile(
    r"\b(acceptable|suitable|sufficient|insufficient|not suitable|not for|"
    r"not appropriate|primary concern|can be used|cannot be used|application|"
    r"structural|packaging|automotive|consumer)\b",
    re.IGNORECASE,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _flag(field: str, action: str, reason: str) -> dict:
    return {"field": field, "action": action, "reason": reason}


def _title(text: str) -> str:
    """Title-case first character only (preserves acronyms like PP, PET)."""
    if not text:
        return text
    return text[0].upper() + text[1:]


def _snake(key: str) -> str:
    """Normalize a property name to snake_case."""
    key = key.strip().lower()
    key = re.sub(r"[^a-z0-9]+", "_", key)
    return key.strip("_")


def _extract_transformation_from_evidence(
    evidence_text: str | None, operation: str | None = None
) -> str | None:
    """
    Scan evidence_text for an explicit transformation operation.
    Returns the matched sentence fragment, or None if none found.
    """
    if not evidence_text:
        return None

    # Split into sentences for finer matching
    for sentence in passage_sentences(evidence_text):
        operations = {match.group().lower() for match in _TRANSFORM_KW.finditer(sentence)}
        if operations and (operation is None or operation in operations) and not _CHAR_PATTERNS.search(sentence):
            return sentence
    return None


# ── Rule 1: Canonical material ────────────────────────────────────────────────

def _normalize_material(value: str | None, flags: list) -> str | None:
    if value is None:
        return None
    canonical = _MATERIAL_CANONICAL.get(value.strip().lower())
    if canonical and canonical != value.strip():
        flags.append(_flag("material", "canonicalized",
                           f"'{value}' normalized to canonical label '{canonical}'."))
        return canonical
    flags.append(_flag("material", "no_change", "Material already canonical or unrecognized."))
    return value


# ── Rule 4/2: Treatment / transformation disambiguation ──────────────────────

def _normalize_treatment_transformation(
    treatment: str | None,
    transformation: str | None,
    evidence_text: str | None,
    flags: list,
) -> tuple[str | None, str | None]:
    """
    Step A — Rule 3/4: If transformation is characterization, null it and
                       try to recover the real operation from evidence_text.
    Step B — Rule 2:   If treatment contains a transformation operation,
                       promote it into the (now possibly empty) transformation slot.
    """
    new_treatment = treatment
    new_transformation = transformation

    # ── Step A: characterization in transformation ──
    if new_transformation and _CHAR_PATTERNS.search(new_transformation):
        if not _TRANSFORM_KW.search(new_transformation):
            flags.append(_flag(
                "transformation", "removed_unsupported",
                f"'{new_transformation}' is testing/characterization, not a processing "
                "operation. Nulled; checking evidence_text for real operation."
            ))
            new_transformation = None

            # Prefer a misplaced processing term only when the source confirms it.
            misplaced = _TRANSFORM_KW.search(new_treatment or "")
            recovered = None
            if misplaced and not _TREATMENT_KW.search(new_treatment or ""):
                recovered = _extract_transformation_from_evidence(evidence_text, misplaced.group().lower())
                if recovered:
                    new_treatment = None
                    flags.append(_flag("treatment", "moved_field", "Source confirms the processing step."))
            if recovered is None:
                recovered = _extract_transformation_from_evidence(evidence_text)
            if recovered:
                flags.append(_flag(
                    "transformation", "extracted_from_source",
                    f"Real transformation extracted from evidence: '{recovered[:80]}…'"
                    if len(recovered) > 80 else f"Real transformation extracted from evidence: '{recovered}'"
                ))
                new_transformation = recovered
        else:
            flags.append(_flag(
                "transformation", "no_change",
                "Transformation contains both processing and characterization terms; kept as-is."
            ))

    # ── Step B: transformation sitting in treatment ──
    if new_treatment and _TRANSFORM_KW.search(new_treatment):
        if not _TREATMENT_KW.search(new_treatment):
            # Entirely a transformation wrongly filed as treatment
            if new_transformation is None:
                flags.append(_flag(
                    "treatment", "moved_field",
                    f"'{new_treatment}' is a transformation operation "
                    "(no treatment keywords). Moved to transformation."
                ))
                flags.append(_flag(
                    "transformation", "extracted_from_source",
                    f"Populated from treatment field: '{new_treatment}'."
                ))
                new_transformation = new_treatment
                new_treatment = None
            else:
                flags.append(_flag(
                    "treatment", "no_change",
                    "Treatment contains transformation keywords but transformation is "
                    "already populated; left unchanged."
                ))
        else:
            flags.append(_flag(
                "treatment", "no_change",
                "Treatment field contains both treatment and transformation keywords; kept as-is."
            ))
    elif new_treatment:
        flags.append(_flag("treatment", "no_change", "Treatment is a valid preprocessing step."))
    else:
        flags.append(_flag("treatment", "no_change", "Treatment is null."))

    if new_transformation is None:
        if transformation is None:
            flags.append(_flag("transformation", "no_change", "Transformation is null."))
    else:
        new_transformation = _title(new_transformation)

    return new_treatment, new_transformation


# ── Rule 4: Output material ───────────────────────────────────────────────────

def _normalize_output_material(value: str | None, flags: list) -> str | None:
    if value is None:
        return None
    canonical = _OUTPUT_MATERIAL_CANONICAL.get(value.strip().lower())
    if canonical and canonical != value.strip():
        flags.append(_flag("output_material", "canonicalized",
                           f"'{value}' normalized to '{canonical}'."))
        return canonical
    flags.append(_flag("output_material", "no_change", "Output material unchanged."))
    return value


# ── Rule 5: Application vs constraint ────────────────────────────────────────

def _normalize_application_constraints(
    application: str | None,
    constraints: list[str],
    flags: list,
) -> tuple[str | None, list[str]]:
    """
    Split negative restriction clauses from application into constraints.
    Remove positive suitability statements that crept into constraints.
    """
    new_application = application
    new_constraints = list(constraints)

    # Split application into positive and negative parts
    if application and _NEGATIVE_KW.search(application):
        sentences = re.split(r"[,;]", application)
        positive_parts, negative_parts = [], []
        for s in sentences:
            s = s.strip()
            if _NEGATIVE_KW.search(s):
                negative_parts.append(s)
            else:
                positive_parts.append(s)

        if negative_parts:
            for neg in negative_parts:
                if neg and _title(neg) not in new_constraints:
                    new_constraints.append(_title(neg))
            flags.append(_flag(
                "application", "moved_field",
                f"Negative restriction(s) moved to constraints: {negative_parts}"
            ))
            new_application = _title(", ".join(p for p in positive_parts if p)) or None
        else:
            flags.append(_flag("application", "no_change", "Application is a positive use statement."))
    elif application:
        flags.append(_flag("application", "no_change", "Application unchanged."))
    else:
        flags.append(_flag("application", "no_change", "Application is null."))

    # Remove positive suitability statements from constraints
    filtered_constraints = []
    for c in new_constraints:
        if _POSITIVE_KW.search(c) and not _NEGATIVE_KW.search(c):
            if new_application is None:
                new_application = _title(c)
                flags.append(_flag(
                    "constraints", "moved_field",
                    f"Positive use statement '{c}' moved from constraints to application."
                ))
            else:
                flags.append(_flag(
                    "constraints", "removed_unsupported",
                    f"Positive use statement '{c}' removed from constraints "
                    "(already captured in application)."
                ))
        else:
            filtered_constraints.append(_title(c))

    return new_application, filtered_constraints


# ── Rule 6: Property changes ──────────────────────────────────────────────────

def _normalize_property_changes(
    property_changes: dict[str, str] | None,
    flags: list,
) -> dict[str, str] | None:
    """
    Normalize property keys to snake_case.
    Remove entries whose values describe application fitness rather than
    a measurable/directional property change.
    """
    if not property_changes:
        flags.append(_flag("property_changes", "no_change", "No property changes to normalize."))
        return property_changes

    normalized = {}
    for key, value in property_changes.items():
        snake_key = _snake(key)
        if _APPLICATION_FITNESS.search(value):
            flags.append(_flag(
                "property_changes", "removed_unsupported",
                f"Entry '{key}: {value}' describes application suitability, "
                "not a measurable property change. Removed."
            ))
            continue
        if snake_key != key:
            flags.append(_flag(
                "property_changes", "canonicalized",
                f"Key '{key}' normalized to '{snake_key}'."
            ))
        normalized[snake_key] = value

    return normalized if normalized else None


# ── Waste normalization ───────────────────────────────────────────────────────

def _normalize_waste(value: str | None, flags: list) -> str | None:
    if value is None:
        return None
    titled = _title(value)
    if titled != value:
        flags.append(_flag("waste", "canonicalized", "Waste title-cased."))
    else:
        flags.append(_flag("waste", "no_change", "Waste unchanged."))
    return titled


# ── Main entry point ──────────────────────────────────────────────────────────

def normalize_evidence(
    raw_extraction: dict,
    evidence_text: str | None = None,
) -> dict:
    """
    Apply all normalization rules to a raw Qwen extraction.

    Parameters
    ----------
    raw_extraction:
        dict produced by EvidenceExtraction.model_dump() — never modified.
    evidence_text:
        Original abstract used as authority for Rule 4 recovery.

    Returns
    -------
    {
        "raw_extraction": {...},
        "normalized_extraction": {...},
        "normalization_flags": [...]
    }
    """
    raw = copy.deepcopy(raw_extraction)   # immutable reference
    norm: dict[str, Any] = copy.deepcopy(raw_extraction)
    flags: list[dict] = []

    norm["material"] = _normalize_material(norm.get("material"), flags)
    norm["output_material"] = _normalize_output_material(norm.get("output_material"), flags)

    norm["treatment"], norm["transformation"] = _normalize_treatment_transformation(
        norm.get("treatment"),
        norm.get("transformation"),
        evidence_text,
        flags,
    )

    norm["application"], norm["constraints"] = _normalize_application_constraints(
        norm.get("application"),
        norm.get("constraints") or [],
        flags,
    )

    norm["property_changes"] = _normalize_property_changes(
        norm.get("property_changes"),
        flags,
    )

    norm["waste"] = _normalize_waste(norm.get("waste"), flags)

    return {
        "raw_extraction": raw,
        "normalized_extraction": norm,
        "normalization_flags": flags,
    }
