# Data workspace

Tracked today are legacy seed utilities, offline schemas/v1.py, illustrative examples and validation tests. Run the root README checks. Never run legacy writers as an installation step.

|Location or future partition|Policy|
|---|---|
|raw/{research_papers,technical_datasheets,industrial_surveys}|Restricted immutable originals or permitted references, outside Git|
|ingestion/|Future discovery, extraction and normalization code|
|extracted/ and generated/|Unreviewed spans and model proposals kept separately with lineage|
|processed/{materials,properties,processes,waste_types,transformations,applications,evidence}|Normalized staging by source revision, outside Git|
|verified/|Approved manifests and immutable releases in controlled storage|
|examples/|Illustrations only. Never index, publish or evaluate as truth.|
|evaluation/|Permissioned fixtures and adjudicated labels in isolated storage|
|seed/|Existing scripts include database writes and historical assumptions. Audit before reuse.|
|Tenant Firestore partitions|Private operations, validation and feedback. Never commit exports.|

Use [dataset architecture](../docs/DATASET_ARCHITECTURE.md) for joins and release rules. Create future partitions as needed.
