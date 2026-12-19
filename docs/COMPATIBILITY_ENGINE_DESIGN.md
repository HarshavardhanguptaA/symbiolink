# Deterministic compatibility policy

Evaluate a single waste lot → pathway → application → target tuple. Build a mandatory rule inventory from reviewed process, transformation, application, receiver and jurisdiction requirements. Missing coverage is unknown, never a vacuous pass. Bind each rule to revision, facts, comparator, evidence and explanation. No threshold without a reviewed source or explicit receiver specification.

|Check|Decision procedure|
|---|---|
|Identity|Match controlled family, approved grades, constituent bounds and prohibited additives. Resolve aliases first.|
|Condition|Check history, sorting, physical form and contaminant limits with method and detection context. Untested is unknown.|
|Performance|Compare mechanical and thermal intervals only after grade, lot history, units, specimen conditions and test methods are comparable.|
|Transformation|Require supported step sequence, available equipment, operating windows and measured or supported output properties. Do not transfer input properties automatically.|
|Use|Check recovered grade, manufacturing window, intended application, safety restrictions, regulatory applicability and receiver-specific exclusions.|
|Scale|Normalize comparable periods, throughput and receiver min/max. Use documented yield and loss bounds. Allow splitting only by explicit agreement.|
|Evidence|Resolve each source, verification, applicability, limitations and conflicts. Missing or disputed critical support stays unknown.|

For allowed interval [a,b] and comparable measurement [l,h] with absolute uncertainty u, pass only when [l−u,h+u] is contained. Disjoint ranges fail. Partial overlap needs measurement or review. Unknown required uncertainty cannot default to zero. For categories use approved membership only. Store observed and required values with units and rule ID in private traces.

Apply precedence over mandatory checks. Any failure yields incompatible. Otherwise any unknown, unsupported claim, missing check or unresolved conflict yields insufficient_information. Otherwise an explicit achievable prerequisite backed by evidence yields conditional and must be resolved before use. Otherwise compatible means compatible according to available evidence. Safety, legal prohibitions and missing measurements cannot be waived as conditions. Keep advisory failures visible. Recheck after any lot, process, demand or evidence revision.
