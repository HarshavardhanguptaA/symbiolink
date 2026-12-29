# Industrial knowledge releases

Use immutable Firestore documents under releases/{version}/{entity}/{id}. A manifest records schema, revision map, checksums, reviewers, vocabulary version, license constraints and index build IDs. Promote one active pointer after validation. Roll back by selecting the prior manifest while honoring withdrawals. Snapshot is a logical offline join, never an entire Firestore document.

|Partition|Relationships and lookup|
|---|---|
|Catalog|Family → Grade → contextual Composition and Property. Process → ProcessRequirement and WasteClass. Index by family, designation and method.|
|Recovery|WasteClass + Family → Pathway → ordered Method references with TransformationRequirement → Recovered → Application and ApplicationRequirement. Look up by classification and family.|
|Support|Rule binds a requirement to Evidence → Publication and measured Property. Maintain reverse dependency lists for retractions.|
|Public observations|Historical manufacturer-reported aggregates with period, metric, units and source locator. Stored offline for analysis. See the [injection molding dataset](../data/public_observations/README.md).|
|Private organizations|organizations/{org}/{entity}/{id} stores Industry, Product, Capability, Waste, Demand and sensitive measurements. Contaminant catalog is shared, lot readings are private.|
|Exchange|Publish a separate expiring grant projection keyed by opaque demand ID. Filter by family and region before checking limits.|
|Decisions|Private Recommendation → Validation → Feedback with frozen request, grant revision and algorithm reference. Append new revisions.|
|Evaluation|Restricted Scenario and fixtures reference frozen releases, excluded from search and learning.|

Translate Firestore timestamps to contract dates and retain original timestamps in audit events. Use explicit joins by stable ID, scoped queries and bounded pages. Materialize indexes only for observed queries. Legacy _id, id and evidence_id need a reviewed crosswalk. Keep original pathway text, units and provenance beside normalized values. Never infer grade from family or assign a bulk family value to every lot.

[Dictionary](DATA_DICTIONARY.md) defines fields. [File layout](../data/README.md) separates working sets. Run structural validation on a permitted export and validate scientific content independently before publication.
