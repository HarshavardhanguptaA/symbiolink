# Phase 1 verification

Base b38a0be3b66be0a19c5ab7c039611dd919bb7738 on origin/main. Fresh clone from the requested HTTPS remote into an empty workspace, clean status before branching. Local development created from main. No push, migration or production data access.

|Check|Observed result|
|---|---|
|Frontend dependency installation|108 packages installed without lifecycle scripts or lockfile. Initial checks while installation was incomplete lacked local binaries.|
|npm run lint|Exit 0 with five warnings. ProfileContext fast refresh twice, WasteStreams and Opportunities mutation warnings, RecommendationView effect state update.|
|tsc -b --force and npm run build|Baseline TS6133 and TS1484 in main.tsx. Corrected only its React import. Both commands then passed, including Vite production bundling.|
|Backend query generator|Three unittest cases passed.|
|Root test_normalizer.py|Baseline 25/27. Treatment expected null and transformation expected blending both failed. The script exits normally despite failures. No normalizer changes.|
|backend/test_api.py|Attempted, no local server listening. Script expects /api/health and top-level candidates, inconsistent with mounted health and nested response.|
|Offline FastAPI TestClient|Five assertions passed using empty mocked collection reads. /health 200, /api/health 404, evidence empty, malformed request 422 and no candidates 404. OpenAPI lists five operations.|
|Schema unittest discovery|Eight tests including example parsing, JSON Schema generation, reference inventory, invalid links, provenance, review, abstention, bounds and mandatory gate checks.|
|Routes|Static App.tsx and Sidebar review, no route edits. No browser or industrial end-to-end validation.|
|Security review|Credential-pattern inspection identified legacy CLI constants. No credential values reproduced. Pattern scans cannot prove absence of secrets.|

## Acceptance

Delivered locally are synchronization, development branch, source audit, purpose and scope, application and workflow design, requirements, stack decisions, all 26 entity definitions, examples, v1 contracts, evidence protocol, AI design, engineering policy, evaluation plan, agent guidance and six-phase roadmap. See [blueprint](PROJECT_BLUEPRINT.md).

**Partial verification.** Full regression assurance is open. Standalone live API, Firestore, OpenAlex, BGE download and Ollama-dependent scripts were not validated end to end. Use a disposable project and controlled services before integration. The failing normalizer checks need a reviewed extraction expectation. No claim of production readiness, verified scientific coverage or industrial accuracy.

**Decisions pending.** Assign data owners and independent reviewers, confirm source rights, approve consent and retention requirements, select representative pilot cases and set performance and retrieval thresholds before evaluation.

## Local application verification

The subsequent local run used Vite on port 5173 and FastAPI on port 8000. Health, Swagger and OpenAPI responded successfully. A read-only Firestore check succeeded. The API returned stored demo paths for PP and HDPE, no match for PET and ABS, and a validation error for a malformed request.

All 11 existing frontend routes responded. Browser checks covered the seven onboarding steps, dashboard, profile, products, materials, waste streams, settings, evidence, the static PP recovery example and an HDPE exchange result. Onboarding saved locally. Development network registration now rejects writes before opening Firestore. Narrow-screen navigation, landing links, recommendation rendering and API probes were corrected during this run.

The production build, TypeScript checks, three query-generator tests and eight schema tests passed. Lint reported five warnings. The two baseline normalizer failures remain. Receiver-specific compatibility and live OpenAlex, BGE and Ollama inference remain open for later verification.

## College demo verification

- Live Ollama extraction reproduced all seven staged findings across two papers. The [rehearsal command](COLLEGE_DEMO.md) then loaded the regenerated drafts into the API and checked approval order, paper URLs, browser and material isolation, and withdrawal with a temporary SQLite database.
- In a separate browser session, approving Reprocessing and Melt flow index produced one conditional PP trial with both publisher links. Withdrawing the test approvals removed the recommendation. The presentation session remained at Pending review.
- The backend ran in offline demo mode with receiver lookup disabled. The presentation starts through the documented loopback commands.
- All 26 data and backend unit tests passed. The legacy normalizer passed all 27 checks after recovering the source-confirmed processing step and retaining genuine preparation. Frontend lint and build completed with lint and bundle-size warnings.
