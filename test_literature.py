import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from backend.app.services.query_generator import generate_queries
from backend.app.services.literature_search import search_openalex

KNOWN_DOI = "10.5923/j.ijme.20170706.03"
KNOWN_TITLE = "Analysis of Impact and Tensile Properties of Recycled Polypropylene"

def main():
    material = "PP"
    process = "Injection Molding"
    waste_type = "Sprues, runners and rejected parts"

    # Step 1: Generate queries
    queries_result = generate_queries(
        industry="Plastic manufacturing",
        process=process,
        material=material,
        waste_type=waste_type
    )
    queries = queries_result["queries"]
    print(f"Generated {len(queries)} queries:")
    for i, q in enumerate(queries, 1):
        print(f"  {i}. {q}")
    print()

    # Step 2: Search OpenAlex
    results = search_openalex(queries, material, process, waste_type)
    print(f"Retrieved {len(results)} results after deduplication:\n")

    known_found = False

    for i, r in enumerate(results, 1):
        doi = r.get("doi") or ""
        if KNOWN_DOI in doi:
            known_found = True

        print(f"=== Result {i} ===")
        print(f"Title: {r['title']}")
        authors = [a for a in r['authors'][:5] if a]
        print(f"Authors: {', '.join(authors)}")
        print(f"Year: {r['year']}")
        print(f"DOI: {r['doi']}")
        print(f"URL: {r.get('url')}")
        print(f"Relevance Score: {r['relevance_score']}")

        evidence = r.get("evidence_text")
        if evidence:
            print(f"Evidence Text (first 500 chars):\n{evidence[:500]}")
        else:
            print("Evidence Text: null")
        print()

    # Step 3: Known-source verification
    print("=" * 60)
    if known_found:
        print(f"FOUND known paper: {KNOWN_TITLE}")
        print(f"DOI: {KNOWN_DOI}")
    else:
        print(f"NOT FOUND in OpenAlex results: {KNOWN_TITLE}")
        print(f"DOI: {KNOWN_DOI}")
        print("OpenAlex did not return this paper for the generated queries.")
    print("=" * 60)

if __name__ == "__main__":
    main()
