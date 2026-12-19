# Proposed POST /api/v1/recommend

Offline [Request and Response](../data/schemas/v1.py) are authoritative for version 1.0. This route is not mounted. Preserve /api/recommend during migration. See [partial input](../data/examples/request.json) and [abstention](../data/examples/response.json).

## Request

Require version, authenticated industry reference, mode (internal, external or both), Waste, Context, origins and missing. Waste carries source classification, product, family, grade, composition, supply with unit and frequency, form, contaminant intervals, property IDs and processing history. Context supplies sector, processes, products, families, grades, origin, equipment, capabilities, internal and authorized receiver demand references, location and operational limits. Resolve references to pinned records. Do not accept private receiver details from a sender.

Use dotted paths such as waste.family for each supplied field's measured, user, assumed or inferred origin. Name absent fields in missing. For mixed-origin observations split records with individual provenance. Assumptions and inferences cannot satisfy mandatory checks. Require measurement links when asserting measured facts.

Reject malformed envelope or inconsistent IDs with 422. Reject unauthorized scopes before lookup. Missing family or unresolvable waste origin blocks path discovery. Missing target process/capability blocks internal evaluation. Missing authorized receiver specification blocks external evaluation. Missing grade, composition, history, form, contamination, properties, throughput or location blocks the relevant mandatory check. Optional gaps remain visible. In both mode preserve eligible results and identify blocked branches in reason and missing.

## Response

Return version, dataset_version, algorithm_version, outcome, recommendations, missing, reason, next_action and notice. Each Recommendation identifies waste, input family, pathway, ordered steps, recovered output, application, mode, receiver and demand when external. Include mandatory flags, check results and reasons, unmet requirements, evidence IDs and limitations, property notes, risks, required validation, lab tests, explanation and next action. Emit score only with reproducible score_basis. Never display it as a probability.

- results requires eligible or explicitly conditional records. Resolve every record in the authorized Snapshot before returning. Response validation alone cannot establish scientific validity.
- insufficient_data requires named gaps and no recommendations. Use for ambiguous or insufficient support.
- no_match requires sufficient evaluation and no viable option. Keep the list empty. Both empty outcomes are successful evaluations over HTTP 200. An unavailable store or failed evaluation returns a redacted 503 with request ID instead.

Every response and item carries “Engineering and material validation required before implementation.” Pin algorithm, index and dataset revisions in the audit trace. Reject unknown major contracts and migrate through tested adapters.
