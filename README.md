# SymbioLink

SymbioLink helps manufacturing MSMEs investigate internal recovery and external uses for post-industrial waste. The first scope covers plastic processing. Engineering and material validation are required before implementation.

**Prototype only. Use isolated demo data.** Onboarding saves locally. Development mode blocks network registration. Internal PP recommendations contain hardcoded claims. External results do not verify the selected receiver. See [release blockers](docs/SECURITY_AND_PRIVACY.md) before running the app.

## Current system

- frontend/ contains the React, TypeScript, Vite and Tailwind interface with browser profile storage.
- backend/app/ serves FastAPI recommendation, evidence and network endpoints over Firebase Admin and Firestore. Matching uses heuristic scores and stored demo evidence. The OpenAlex, BM25, BGE and Ollama/Qwen research pipeline is separate.
- data/seed/ contains historical Firestore scripts. Do not run these as setup. Preserve original process documents, including injection_molding and extrusion. Keep indian_plastic_waste statistics separate from process evidence.
- [Phase 1 contracts](data/README.md) are offline Pydantic models and examples. The active API still accepts the legacy six-field request.

## Documentation

Start with the [project blueprint and full document index](docs/PROJECT_BLUEPRINT.md). Review the [audit](docs/REPOSITORY_AUDIT.md), [workflows](docs/USER_WORKFLOWS.md), [dataset](docs/DATASET_ARCHITECTURE.md), [decision pipeline](docs/AI_ARCHITECTURE.md), [roadmap](docs/DEVELOPMENT_ROADMAP.md) and [verification results](docs/VERIFICATION.md). Contributors should read [AGENTS.md](AGENTS.md).

## Local checks

Use Python 3.11 with Pydantic 2.7+ and Node 24 as a starting point. From the root, run each group separately. The normalizer script prints its own summary even on failure.

~~~sh
python -m unittest discover -s data/validation
python test_normalizer.py
cd backend
python -m unittest app.services.test_query_generator
~~~

~~~sh
cd frontend
npm install
npm run lint
npm run build
~~~

For isolated integration install backend/requirements.txt in a virtual environment. Review the root and frontend environment templates. Configure a disposable Firebase project with isolated credentials outside source control and verify the target before startup. Never rely on shared CLI credentials. From backend run python -m uvicorn app.main:app on port 8000. From frontend run npm run dev. Vite proxies /api to the local server. Health is GET /health on the backend. Live research scripts require separate model or network access.
