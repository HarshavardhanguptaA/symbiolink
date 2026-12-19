# Security and privacy release gate

Use synthetic inputs only in an isolated environment. Do not expose the prototype publicly. This is a source review, not a deployment assessment.

**Blockers.** firestore.rules permits every authenticated client to read and write every matched document. FastAPI main.py uses wildcard CORS with credentials and routes lack identity checks. Registration accepts arbitrary profile fields and document IDs. Onboarding publishes by default. The network read projects only a subset, but the stored profile includes private operational details. Browser persistence, console feedback and raw exception responses compound exposure.

**Credential handling.** Firebase helpers, matching and seed scripts contain CLI client credential constants and local token access paths. Treat them as security findings. Inventory ownership, remove fallback from deployed code, review exposure and revoke affected credentials where appropriate. Keep server identity outside source and browser builds. Ignore rules alone cannot protect history. Never log tokens or include profile details in public research queries.

|Principal|Allowed target access|
|---|---|
|Member|Own organization drafts and authorized results only|
|Organization publisher|Explicitly selected demand fields, expiry, region and opaque contact handle|
|Other organization|Active consented projection only. No source profile, prices, exact location or private reports|
|Engineer|Assigned cases and append-only reviews within scope|
|Curator|Licensed knowledge staging and review, independent approval for promotion|
|Service|Minimum scoped operations, independently authorize each Admin call|

Before pilot, verify Firebase identity and membership server-side, deny direct private access by default, generate IDs server-side and restrict origins. Enforce payload limits, rate limits, server-side allowlists and redacted errors. Require opt-in, preview, withdrawal, expiry and cache eviction. Partition local drafts by session and clear on sign-out. Agree retention, deletion, backup access and audit retention with each organization before collection.

Test two tenants and anonymous callers against reads, list queries, writes, forged IDs, shared caches, revoked grants and report exports in an emulator. Reject untrusted document instructions, enforce licensed excerpt limits and review outgoing model inputs. No tenant data enters training without separate consent.
