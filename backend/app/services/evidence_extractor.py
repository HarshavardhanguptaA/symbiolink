"""
SymbioLink — Evidence Extractor Service
=======================================
Extracts structured scientific facts from evidence text using
qwen3:4b-instruct via Ollama's /api/chat endpoint with JSON schema
enforcement through the "format" parameter.

Extracts ONLY facts explicitly stated in the source.
Semantic normalization is allowed; inference is not.
"""

import json
import logging
import urllib.request
from typing import Optional

from pydantic import BaseModel, Field

log = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b-instruct"
MAX_RETRIES = 2


# ── Pydantic schema ──────────────────────────────────────────────────────────

class EvidenceExtraction(BaseModel):
    material: Optional[str] = Field(
        default=None,
        description="The material explicitly studied in the evidence."
    )
    waste: Optional[str] = Field(
        default=None,
        description="The waste or feedstock explicitly identified by the source."
    )
    treatment: Optional[str] = Field(
        default=None,
        description="Cleaning, drying, sorting, washing, shredding, or grinding operation explicitly stated. null if none."
    )
    transformation: Optional[str] = Field(
        default=None,
        description="Physical/processing operation converting input into recovered material (blending, reprocessing, extrusion, etc.)."
    )
    output_material: Optional[str] = Field(
        default=None,
        description="The recovered or reprocessed material explicitly described."
    )
    application: Optional[str] = Field(
        default=None,
        description="Application or use case explicitly stated or directly described."
    )
    property_changes: Optional[dict[str, str]] = Field(
        default=None,
        description="Explicitly reported changes in properties. Keys are property names, values describe the change."
    )
    constraints: list[str] = Field(
        default_factory=list,
        description="Explicit restrictions, limitations, or unsuitable use cases stated by the source."
    )


# ── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a materials-science evidence extractor.

Read the supplied evidence text. For each field, extract the relevant fact
ONLY if it is explicitly stated or directly described in the evidence.

You may normalize or paraphrase a statement as long as the meaning remains
identical to the source.

RULES:
- Return null for any field where the evidence does not contain the information.
- Do NOT return the string "not specified" — use null instead.
- Do NOT introduce facts from external knowledge.
- Do NOT add chemical processes, temperatures, or numerical values not in the evidence.
- Direct semantic normalization of an explicit statement IS allowed.
- For property_changes, use descriptive keys (e.g. "tensile_strength", "impact_strength").
- For constraints, list each limitation as a separate array element."""


def _build_user_message(material: str, process: str, waste_type: str, evidence_text: str) -> str:
    return f"""Context (for reference — do NOT copy into output if unsupported by evidence):
  Material: {material}
  Process: {process}
  Waste: {waste_type}

Evidence text:
\"\"\"{evidence_text}\"\"\""""


def _call_ollama(messages: list, schema: dict) -> tuple[int, str]:
    """Call Ollama /api/chat with structured output format. Returns (status, content)."""
    payload = json.dumps({
        "model": MODEL,
        "stream": False,
        "think": False,
        "format": schema,
        "options": {
            "temperature": 0
        },
        "messages": messages
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(req, timeout=120) as response:
        status = response.status
        result = json.loads(response.read().decode("utf-8"))
        content = result.get("message", {}).get("content", "")
        return status, content


def extract_evidence(
    material: str,
    process: str,
    waste_type: str,
    evidence_text: str
) -> dict:
    """
    Extract structured facts from evidence_text using Ollama structured output.

    Returns a dict with:
      - http_status: HTTP status code from Ollama
      - raw_content: raw response.message.content string
      - parsed: EvidenceExtraction model instance, or None
      - parsed_json: dict from the parsed model, or None
      - error: error message if failed, else None
    """
    if not evidence_text:
        return {
            "http_status": None,
            "raw_content": None,
            "parsed": None,
            "parsed_json": None,
            "error": "No evidence_text provided"
        }

    schema = EvidenceExtraction.model_json_schema()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": _build_user_message(material, process, waste_type, evidence_text)}
    ]

    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            http_status, raw_content = _call_ollama(messages, schema)

            parsed = EvidenceExtraction.model_validate_json(raw_content)

            return {
                "http_status": http_status,
                "raw_content": raw_content,
                "parsed": parsed,
                "parsed_json": parsed.model_dump(),
                "error": None
            }

        except Exception as e:
            last_error = str(e)
            log.warning("Extraction attempt %d/%d failed: %s", attempt, MAX_RETRIES, last_error)

    return {
        "http_status": None,
        "raw_content": raw_content if "raw_content" in dir() else None,
        "parsed": None,
        "parsed_json": None,
        "error": f"Failed after {MAX_RETRIES} attempts. Last error: {last_error}"
    }
