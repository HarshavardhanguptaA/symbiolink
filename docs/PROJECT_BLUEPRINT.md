# SymbioLink engineering guide

Start with a specific lot and a decision. Can this facility reuse it, or can an authorized receiver consume the recovered output? An acceptable result includes a defensible refusal to recommend. The prototype cannot yet certify either route.

1. Read [problem](PROBLEM_STATEMENT.md), [boundary](PROJECT_SCOPE.md) and [requirements](SYSTEM_REQUIREMENTS.md) to decide what to build.
2. Compare [source audit](REPOSITORY_AUDIT.md) with [target architecture](SYSTEM_ARCHITECTURE.md), [decisions](ARCHITECTURAL_DECISIONS.md) and [access controls](SECURITY_AND_PRIVACY.md).
3. Walk the [sitemap](APPLICATION_SITEMAP.md), [screen contracts](PAGE_SPECIFICATIONS.md) and [workflows](USER_WORKFLOWS.md).
4. Prepare [datasets](DATASET_ARCHITECTURE.md) using the [dictionary](DATA_DICTIONARY.md) and [evidence protocol](SCIENTIFIC_EVIDENCE_STRATEGY.md).
5. Implement [decision stages](AI_ARCHITECTURE.md), [wire contracts](AI_INPUT_OUTPUT_SPECIFICATION.md) and [constraint policy](COMPATIBILITY_ENGINE_DESIGN.md). Use [evaluation](AI_EVALUATION_STRATEGY.md) before exposing results.
6. Follow the [release gates](DEVELOPMENT_ROADMAP.md) and [verification record](VERIFICATION.md).

These specifications describe intended behavior unless explicitly marked current. Phase 1 supplies offline contracts. Existing clients still use the prototype API.
