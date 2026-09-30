"""
Diagnostic: Evidence Extraction Pipeline
=========================================
Single test case: PP / Injection Molding / Sprues-runners

Retrieves ACTUAL evidence_text from OpenAlex for the known paper,
then feeds it to qwen3:4b-instruct via Ollama API and prints
the full diagnostic chain.
"""
import sys
import io
import json
import urllib.request
import urllib.parse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── Step 0: Config ────────────────────────────────────────────────────────────

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen3:4b-instruct"

KNOWN_DOI = "10.5923/j.ijme.20170706.03"
KNOWN_TITLE = "Analysis of Impact and Tensile Properties of Recycled Polypropylene"

MATERIAL = "PP"
PROCESS = "Injection Molding"
WASTE_TYPE = "Sprues, runners and rejected parts"


def reconstruct_abstract(inverted_index: dict) -> str:
    """Reconstruct abstract from OpenAlex inverted index."""
    if not inverted_index:
        return None
    try:
        max_idx = max(idx for indices in inverted_index.values() for idx in indices)
        words = [""] * (max_idx + 1)
        for word, indices in inverted_index.items():
            for idx in indices:
                words[idx] = word
        return " ".join(words)
    except Exception:
        return None


def fetch_paper_from_openalex(doi: str) -> dict:
    """Fetch a specific paper by DOI from OpenAlex."""
    url = f"https://api.openalex.org/works/doi:{doi}"
    req = urllib.request.Request(url, headers={
        'User-Agent': 'SymbioLink/1.0 (mailto:test@example.com)'
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"[ERROR] OpenAlex lookup failed for DOI {doi}: {e}")
        return None


def build_extraction_prompt(material: str, process: str, waste_type: str, evidence_text: str) -> str:
    """
    Build the extraction prompt that would be sent to Qwen.
    This is the prompt we want to diagnose.
    """
    return f"""You are a materials-science evidence extractor.

Input:
Material: {material}
Process: {process}
Waste: {waste_type}

Evidence text:
\"{evidence_text}\"

Extract ONLY:
- material
- waste_type
- treatment
- transformation
- output_material
- application
- property_changes
- constraints

Return ONLY valid JSON. No explanation, no markdown, no analysis."""


def call_qwen(prompt: str) -> str:
    """Call qwen3:4b-instruct via Ollama REST API."""
    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }).encode('utf-8')

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get("response", "")
    except Exception as e:
        return f"[ERROR] Ollama call failed: {e}"


def main():
    sep = "=" * 70

    # ── Step 1: Fetch paper from OpenAlex ─────────────────────────────────
    print(sep)
    print("STEP 1: FETCH PAPER FROM OPENALEX")
    print(sep)

    work = fetch_paper_from_openalex(KNOWN_DOI)

    if not work:
        print(f"\nOpenAlex did NOT return data for DOI: {KNOWN_DOI}")
        print("Cannot proceed with diagnostic — no evidence_text available.")
        print("This is the ROOT CAUSE: the evidence pipeline has no actual source text to extract from.")
        return

    title = work.get("title", "")
    doi = work.get("doi", "")
    abstract_index = work.get("abstract_inverted_index")
    evidence_text = reconstruct_abstract(abstract_index)

    # ── Step 2: Print source diagnostics ──────────────────────────────────
    print(f"\n{sep}")
    print("STEP 2: SOURCE DIAGNOSTIC")
    print(sep)

    print(f"\n1. Source Title:\n   {title}")
    print(f"\n2. Source DOI:\n   {doi}")

    print(f"\n3. EXACT evidence_text being passed to Qwen:")
    if evidence_text:
        print(f"   ---BEGIN EVIDENCE TEXT---")
        print(f"   {evidence_text}")
        print(f"   ---END EVIDENCE TEXT---")
    else:
        print(f"   evidence_text = null")
        print(f"   OpenAlex has NO abstract for this paper.")
        print(f"   This is the ROOT CAUSE: without source text, any extraction")
        print(f"   would be fabricated from the input metadata alone.")

    char_count = len(evidence_text) if evidence_text else 0
    word_count = len(evidence_text.split()) if evidence_text else 0
    print(f"\n4. Number of characters in evidence_text: {char_count}")
    print(f"\n5. Number of words in evidence_text: {word_count}")

    if not evidence_text:
        print(f"\n{sep}")
        print("DIAGNOSTIC COMPLETE — NO EVIDENCE TEXT AVAILABLE")
        print(sep)
        print("\nThe extraction prompt would receive NO actual source content.")
        print("Qwen would be forced to fabricate from input metadata alone.")
        print("This explains why previous outputs were 'not specified'.")
        return

    # ── Step 3: Build and print the extraction prompt ─────────────────────
    prompt = build_extraction_prompt(MATERIAL, PROCESS, WASTE_TYPE, evidence_text)

    print(f"\n{sep}")
    print("STEP 3: EXACT EXTRACTION PROMPT SENT TO QWEN")
    print(sep)
    print(prompt)

    # ── Step 4: Call Qwen ─────────────────────────────────────────────────
    print(f"\n{sep}")
    print("STEP 4: CALLING qwen3:4b-instruct via Ollama API...")
    print(sep)

    raw_response = call_qwen(prompt)

    print(f"\n{sep}")
    print("STEP 5: RAW QWEN RESPONSE")
    print(sep)
    print(raw_response)

    print(f"\n{sep}")
    print("DIAGNOSTIC COMPLETE")
    print(sep)


if __name__ == "__main__":
    main()
