# SymbioLink

SymbioLink helps manufacturing MSMEs investigate internal recovery and external uses for post-industrial waste. The first scope covers plastic processing. Engineering and material validation are required before implementation.

**Prototype. Use isolated demo data.** Onboarding saves locally. The classroom pilot uses approved paper findings to propose a conditional trial for polypropylene injection-molding scrap. Receiver suitability and lot-level feasibility require separate validation. See the [college demo guide](docs/COLLEGE_DEMO.md) for the local walkthrough and [release blockers](docs/SECURITY_AND_PRIVACY.md) for deployment scope.

## Current system

- frontend/ contains the React, TypeScript, Vite and Tailwind interface with browser profile storage.
- backend/app/ serves FastAPI recommendations and paper reviews from local data and SQLite. Optional receiver lookups use Firebase Admin and Firestore. The classroom extraction step uses local Ollama and curated public paper passages.
- data/seed/ contains historical Firestore scripts. Do not run these as setup. Preserve original process documents, including injection_molding and extrusion. Keep indian_plastic_waste statistics separate from process evidence.
- [Phase 1 contracts](data/README.md) are offline Pydantic models and examples. The active API still accepts the legacy six-field request.

## Documentation

Start with the [project blueprint and full document index](docs/PROJECT_BLUEPRINT.md). Review the [audit](docs/REPOSITORY_AUDIT.md), [workflows](docs/USER_WORKFLOWS.md), [dataset](docs/DATASET_ARCHITECTURE.md), [decision pipeline](docs/AI_ARCHITECTURE.md), [roadmap](docs/DEVELOPMENT_ROADMAP.md) and [verification results](docs/VERIFICATION.md). Contributors should read [AGENTS.md](AGENTS.md).

## Local checks

Use Python 3.11 with Pydantic 2.7+ and Node 24 as a starting point. From the root, run each group separately.

~~~sh
python -m unittest discover -s data/validation
python test_normalizer.py
cd backend
python -m unittest app.routes.test_paper_approvals app.routes.test_paper_drafts app.routes.test_industry_data app.services.test_evidence_extractor app.services.test_query_generator
~~~

~~~sh
cd frontend
npm install
npm run lint
npm run build
~~~

Install `backend/requirements.txt` in a virtual environment. Follow the [college demo guide](docs/COLLEGE_DEMO.md) to run the approval and recommendation flow without Firebase credentials. For separate network integration, use a disposable Firebase project with isolated credentials outside source control. Vite proxies `/api` to the local server. Health is `GET /health` on the backend.
