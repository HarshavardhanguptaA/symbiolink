# Evidence acquisition and review

No collection job runs in Phase 1. Treat the following as candidate channels subject to access and reuse checks.

|Channel|Use and limits|
|---|---|
|OpenAlex, Crossref, open repositories|Discover identifiers and versions. Verify the primary publication, review status and corrections separately.|
|Experimental papers and reviews|Extract measured results from primary experiments. Use reviews for context and discovery.|
|NIMS PoLyInfo, NIST, standards|Locate grade records, test definitions and applicable scope. Confirm edition, license and method equivalence.|
|Manufacturer sheets|Record supplier, grade and revision. Label supplier claims separately from independent trials.|
|Government, CPCB, industrial surveys|Track geography, reporting period and sampling. Aggregate waste volumes cannot validate a pathway.|
|User measurements, lab reports, expert reviews|Record instrument, method, lot, authority and disclosure rights. Expert judgments retain their underlying evidence.|
|Model suggestions|Store prompt/model version and source spans in staging. Never promote a model suggestion as evidence.|

## Publication procedure

The [local paper review page](PAPER_REVIEW.md) stages sentence-based findings from two public polypropylene publications. Source checks and explicit approvals apply to a specific draft revision and browser session. Only current approvals can support the local conditional trial. Production publication follows the release procedure below.

1. Discover by family, aliases, grade, process, waste and application. Log query and date without private identifiers.
2. Retrieve permitted versions only. Record rights for storage, indexing, excerpts and redistribution separately. If unclear retain allowed metadata and a locator only. Do not bypass access controls.
3. Extract text and tables with page, section, row and checksum. Flag OCR ambiguity. Filter for actual input, process and endpoint relevance.
4. Create one draft Evidence per atomic claim. Link Publication, grade, method, measured properties, test conditions, limitations and quality rationale. Preserve original units and distinguish authors' findings from inference.
5. Normalize terminology and dimensions using reviewed mappings. Validate ranges, uncertainty, mass balance, identifiers, rights and missingness. Quarantine unsupported conversions.
6. Deduplicate by canonical DOI or normalized title, authors and year then content fingerprint. Link versions and repeated reports of one experiment. Preserve disagreements.
7. Store drafts and supporting spans separately. A second reviewer checks the source, applicability and limitations. Direct support requires comparable grade, history, method, conditions and use. Indirect evidence aids discovery. Conflicting or unassessed decisive claims block release for that use.
8. Publish approved records in a signed-off release manifest. Monitor corrections and rights changes. Withdraw affected records, invalidate derived indexes and flag saved decisions for review.
