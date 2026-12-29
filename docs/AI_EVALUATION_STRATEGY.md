# Offline evaluation protocol

Curate permissioned, de-identified cases with frozen request, evidence, receiver scope, expected gates, eligible pathway IDs, relevance order, necessary tests and abstention rationale. Two engineers label independently before seeing model output. A third adjudicates disagreements. Record dissent and revision. Split by facility, related lots and publication family, hold out later cases and keep hidden labels out of indexes. These are test designs, not observed outcomes.

|Case|Expected assertion|
|---|---|
|Reviewed direct reuse|Return only the supported zero-step route.|
|Transformation required|Keep ordered prerequisites and reject shortcuts.|
|Internal line|Only own qualified equipment is available.|
|External demand|Match the authorized receiver and application together.|
|Wrong family|Exclude even if names overlap.|
|Incompatible process|Block outside the approved window.|
|Contamination above limit|Reject affected path.|
|Missing required grade|Request grade.|
|Missing required property|Request comparable test.|
|Insufficient evidence|Abstain even with a linked but unresolved ID.|
|Receiver forbids form|Exclude that pair independently.|
|Quantity outside mandatory range|Exclude without authorized split.|
|Misleading semantic similarity|High retrieval rank cannot rescue a failure.|
|Conflicting comparable studies|Escalate and withhold affected decision.|
|Unsupported model sentence|Remove generated text and return grounded trace.|
|Complete search, no suitable option|Return no_match with reasons.|

## Measurement

The [polypropylene extraction pilot](PP_EXTRACTION_PILOT.md) is a small offline check of the existing local extractor on public passages. The industrial decision evaluation below requires its own reviewed fixtures.

At candidate level identify tuples by path, application and target. Report conditional reviews separately. Precision = correct returned / returned. Recall = correct returned / eligible gold. At fixed preregistered K use hits in first K divided by K and by eligible gold respectively. NDCG@K divides sum of reviewed gains discounted by log2(rank+1) by the ideal sum. Define gains with reviewers before testing. Report undefined denominators separately.

Measure four-state accuracy over labelled tuples and confusion by class. False-positive rate = erroneous positives / gold negatives. Constraint violation rate = returned proposals violating any mandatory rule / returned proposals. Attribution accuracy = correctly supported claim-source pairs / cited pairs. Unsupported claim rate = unsupported technical claims / technical claims including uncited claims. Appropriate abstention = correct abstentions / cases requiring abstention. Also report unnecessary abstentions and wrong no_match reasons.

Compare structured-only, BM25, dense and hybrid retrieval on the same snapshot. Measure end-to-end and stage p50/p95 latency, warm and cold, with failures. Report counts, case-level uncertainty and slices by material, process and missingness. Any observed mandatory violation, leaked record or unsupported technical claim blocks promotion. Review false positives before recall gains. Agree remaining thresholds with pilot engineers before opening the holdout.
