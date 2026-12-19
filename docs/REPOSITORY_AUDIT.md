# Source audit at b38a0be

Scope covers the 114 tracked paths in the fresh main checkout. Findings refer to source and local checks. Firestore contents, deployed policies, citations and actual industrial outcomes were not independently verified. The old README describes a seed-only phase and future UI/API. Both are already present.

## Actual user journey

- frontend/src/main.tsx wraps React in StrictMode and an error boundary. App.tsx mounts ProfileProvider, BrowserRouter, landing, onboarding and nine shell screens with wildcard redirect. components/Sidebar.tsx hides its fixed navigation below lg. Header, AppShell and state components sit alongside page-specific handling. No sign-in boundary in App.tsx.
- pages/Onboarding.tsx collects industry, products, materials, percentage mapping, waste and demand then review. context/ProfileContext.tsx persists symbiolink_profile in localStorage, supplies loadDemo and sends the spread profile with generated facility ID and public_demo on finish. It never checks response status. Profile, Products, Materials and WasteStreams operate on browser state. Dashboard sums quantities without normalizing units. Settings provides local profile controls.
- WasteStreams opens recommendation by waste_id. RecommendationView.tsx lines 58–85 bypass the API for internal use, hardcode PP output, applications, blend advice, yield, maturity and a paper summary. Other materials get an error. Display fallbacks include yield even if the server supplied none. These values have no lot-specific validation. loadDemoFeedback prepopulates an assessment and submitFeedback logs it to the console.
- Opportunities.tsx fetches network demands, compares words/substrings and quantity locally and passes demand_id. RecommendationView fetches the receiver separately. Its six-field request substitutes Unknown and zero, assumes kg/month and omits demand, measurements and capability. The selection checks waste_type and process absent from orchestrator items then defaults to the first item. Receiver suitability is never established.
- services/api.ts uses Axios with a configurable base for recommendations. Evidence.tsx, network reads and registration use relative fetch through the Vite /api proxy locally. Production needs consistent routing. types.ts and types/index.ts diverge on Profile and ApiResponse. Loose any arrays obscure the response mismatch.

## Mounted FastAPI surface

|Method and path|Behavior and risk|
|---|---|
|GET /health|Static OK in backend/app/main.py. routes/health.py is separate and unmounted. No dependency readiness.|
|POST /api/recommend|models/recommendation.py requires industry, process, material, waste_type, quantity_kg_month and location. No positive quantity check. routes/recommendation.py caches full collections globally without refresh, returns 404 for empty and leaks exception details on 500.|
|GET /api/evidence|Returns the entire evidence collection without paging or rights projection.|
|POST /api/network/register|routes/network.py accepts arbitrary dictionaries and sets a caller-selected document or unknown. No ownership guard. Simulated success if DB falsy, initialization occurs outside try.|
|GET /api/network/demands|Streams public_demo profiles and projects company, location and demands. Query errors become empty lists.|

## Decision path

backend/app/matching_engine.py lines 198–294 rejects explicit unusable flags, family inequality and some missing evidence lists. Missing usability defaults open. Application filtering uses substrings and discards failures. Even an empty surviving list allows a candidate. Process and waste similarity, material match, transformation presence, best application and evidence ID presence produce a fixed weighted ordering. A missing transformation can become PP blending. These scores lack calibration.

services/recommendation_orchestrator.py calls this matcher, initializes application status to PASS, reads evidence again despite cache, assigns fixed hybrid score and can substitute an internal ID for DOI. firebase.read_collection adds _id while resolution looks for id or evidence_id. Unresolved links can leave recommendations intact. Conflicts and review flags are constant. Zero papers considered in demo mode is labelled retrieval failure by the route.

services/evidence_pipeline.py connects query_generator, OpenAlex search and abstract reconstruction, literature_reranker (BM25 or fallback plus lazy BGE), evidence_extractor (local Ollama Qwen structured output) and evidence_normalizer. Imported by the orchestrator but bypassed. literature_search.retrieve_and_extract is another entry. Config model defaults and extractor model tag differ. services/network_matching.py duplicates browser heuristics without a mounted caller. Missing strings can pass substring checks and two absent contamination values compare equal.

## Storage and maintenance

- firebase.json, .firebaserc, firestore.rules and empty composite indexes configure Firestore. backend/app/config.py uses settings, firebase.py Admin and CLI credential fallback. See [security](SECURITY_AND_PRIVACY.md). Environment templates are configuration hints only.
- data/seed targets materials, plastic_process_knowledge, transformation_pathways, application_requirements and evidence_records. indian_plastic_waste is contextual statistics referenced by Firebase verification. seed_evidence.py links PP and HDPE, disables PET and describes unsupported LDPE/PVC. seed_pathways.py includes PET metadata. Script order matters. Read-back checks establish persistence only. Audit and patch utilities duplicate REST/token handling. backend/seed_network.py writes demo facilities to symbiosis_network.
- Root generate*, implement*, redesign and fix scripts are historical utilities outside application startup. Avoid rerunning file writers. frontend/README.md is separate from project instructions. package.json has no test script, lockfile is ignored, backend requirements use lower bounds. Reproduction needs pinned environments.
- Executable coverage includes query unit tests and standalone scripts with hardcoded profiles, credential, running API, model or network assumptions. Duplicate test_api.py names complicate global discovery. See [verification](VERIFICATION.md). Missing coverage includes access isolation, decision gates on real inputs, UI flows, evidence conflicts and service failures.
