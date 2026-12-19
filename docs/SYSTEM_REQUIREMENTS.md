# Acceptance requirements

|Capability|Required observable behavior|
|---|---|
|Onboarding|Authenticate, select organization, resume private drafts, require separate publication consent.|
|Profiling|Link products to processes, grades and quantities. Reject invalid complete mass balances.|
|Waste|Capture lot, origin, history, form, measured contaminants and unknowns. Preserve original units.|
|Demand|Owner edits quantity window, period, forms, grades, processing and application limits. Expired demands cannot match.|
|Dataset administration|Stage imports, quarantine invalid references, compare revisions and publish a reviewed snapshot.|
|Evidence|Locate each claim, show limitations, record disagreement and revoke unsupported links.|
|Generation|Return a versioned result, abstention or explicit service failure. Replay against pinned versions.|
|Internal recovery|Check own equipment, transformation and target process. Show missing tests.|
|External symbiosis|Evaluate a specific consented demand against recovered output and receiver limits.|
|Explanation|Show every mandatory decision, evidence locator, uncertainty and validation notice.|
|Validation|Record independent assessment, tests, trial, disposition and subsequent feedback without overwriting history.|
|Analytics|Aggregate confirmed outcomes by comparable unit and period. Require baseline and method for benefit estimates.|

## Quality gates

Accuracy and explainability use the [evaluation protocol](AI_EVALUATION_STRATEGY.md). Require reproducible status and ordering for a frozen request, snapshot, rule set and algorithm. Keep append-only actor, time, version, decision and correction records. Validate referential integrity and units before publication. Enforce [privacy](SECURITY_AND_PRIVACY.md) with negative cross-tenant tests.

Bound remote calls, retries and concurrency. Surface stale versions, unavailable dependencies and partial results separately. Idempotently retry writes by request ID. Test outage recovery and rollback to an immutable prior release. Page queries, precompute indexes and load-test increasing corpus and tenant sizes. Record cold and warm p50/p95 latency and resource use before agreeing service budgets with pilot users.

Keep adapters separate from domain rules. Require contract tests, documentation changes and migration notes for incompatible revisions. Test keyboard completion, focus restoration, screen reader labels and narrow screens for all primary workflows.
