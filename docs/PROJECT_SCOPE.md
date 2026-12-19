# First release boundary

Design for plastics MSMEs, converters, generators, recyclers, recovered feedstock buyers and their process engineers and managers. Prioritize segregated post-industrial streams. Mixed municipal inputs, sales transactions, automatic process settings, certification, carbon estimates and model training are out of scope.

|Dimension|Target vocabulary|Reconciliation|
|---|---|---|
|Family|PP, HDPE, LDPE, PET, PVC|seed_materials.py includes ABS and lacks PET. Retain ABS outside MVP. Reconcile PET with the disabled pathway before adding reviewed grade records.|
|Process|Injection molding, extrusion, blow molding, film blowing, compounding|Preserve legacy and v2 process IDs. Treat extrusion_compounding as a specific variant requiring reviewed mapping.|
|Use|Direct internal reuse, internal transformation, external processing or consumption|Existing internal view handles only PP. Network candidates do not establish technical fit.|

Coverage means each combination has an explicit reviewed disposition or documented gap. No assumption of suitability across the matrix. Extend families, quantity dimensions, methods, property vocabularies and review packs independently for textiles, metals, rubber, paper, wood, glass and other by-products. Version schema changes before accepting new units.
