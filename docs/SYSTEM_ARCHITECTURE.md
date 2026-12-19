# Target architecture

React routes → authenticated FastAPI boundary → tenant context loader → decision service → validated response → review workspace. A separate offline ingestion path publishes versioned knowledge to Firestore and derived retrieval indexes. Keep these as modules in the existing repository.

|Boundary|Responsibility|Failure behavior|
|---|---|---|
|HTTP adapter|Validate version, identity, membership and scope. Resolve allowed IDs server-side.|Reject invalid requests and unauthorized access before loading data.|
|Repositories|Read private lot and capabilities, consented demand projection, immutable knowledge release.|Missing fact triggers clarification. Infrastructure outage returns retryable failure.|
|Retrieval|Build filtered candidate lists from release-specific lexical and vector indexes.|Record degraded mode. Never substitute unreviewed records.|
|Domain|Enumerate paths and check each application and demand independently. Rank eligible items.|Persist rejection trace privately. Return no_match only after adequate search.|
|Explanation|Render grounded checks and publish permitted references.|Use deterministic templates if the model fails.|
|Review|Append validation, outcomes and immutable request references.|Reject stale updates and report conflict.|

Keep the legacy endpoint isolated until a versioned adapter passes replay tests. Build indexes off the request path. Key caches by tenant, scope, consent revision and dataset version. Invalidate on revocation. Use request IDs across logs without recording industrial payloads. See [storage](DATASET_ARCHITECTURE.md) and [decision design](AI_ARCHITECTURE.md).
