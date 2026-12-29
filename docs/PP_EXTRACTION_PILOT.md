# Polypropylene paper extraction pilot

This classroom pilot checks how the existing local Qwen model handles three short passages from two open-access papers about polypropylene injection molding. It evaluates passage extraction and abstention. Full-paper ingestion, retrieval quality, and industrial compatibility require separate evaluations.

## Cases

| Case | What the output should preserve | Source |
|---|---|---|
| Recycling method | Polymer, the drying time and temperature, recycling operations, cycle count and recovered form | [Huang and Peng, 2021, section 2.1](https://www.mdpi.com/2071-1050/13/19/11085) |
| Measured flow | Polymer and the direction of both measured trends as recycling cycles increased | [Zheng, Li, Wang, Liew and Peng, 2025, figures 5 and 12](https://www.mdpi.com/2673-4591/92/1/88) |
| Caption only | Abstain from filling fields when the caption names a variable without providing a result | [Zheng, Li, Wang, Liew and Peng, 2025, figure 14 caption](https://www.mdpi.com/2673-4591/92/1/88) |

The [fixture](../data/evaluation/pp_extraction_pilot.json) labels each passage as a paraphrase, excerpt, or combination and records the DOI and locator. Both publications use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The evaluation caller supplies “sprues and runners” as a search hint. The original implementation included it in the model prompt, which let the pilot test whether the model copied unsupported facts.

## Reproduce

With Ollama running locally and `qwen3:4b-instruct` available, run this command from `backend/`.

```sh
python -X utf8 -m app.evaluation.extraction_pilot
```

The command prints one JSON line per case with the source locator, expected facts and abstentions, structured model output, normalized output, and elapsed time. Compare both outputs with the fixture and cited passage. A successful process exit only indicates that the model responded with valid structured output.

## Baseline

Ollama 0.40.26 ran `qwen3:4b-instruct` (local model ID `0edcdef34593`) at temperature 0. The original prompt returned valid JSON on all three cases.

| Case | Baseline observation |
|---|---|
| Recycling method | Identified PP. Left drying, transformation and output blank. |
| Measured flow | Got both directions right. Omitted the polymer and the relationship to the number of recycling cycles. |
| Caption only | Left all unsupported fields blank. |

Observed elapsed times were 49.06 s on the first request, then 6.75 s and 6.14 s. These are measurements from one local run.

An intermediate run required all output keys, allowed explicit nulls for unknowns, and added field-specific extraction instructions. The model recovered the process and the treatment, and also copied unsupported sprues and runners into the methods case and PP into the caption case. The final extractor passes only the paper passage to Ollama. It continues to accept the search context from existing callers.

## Final offline run

All three responses passed schema validation. Two cases met their reference expectations. The methods case still failed factual review.

| Case | Result | Elapsed |
|---|---|---|
| Recycling method | Identified the polymer and reported the recycling sequence and five-cycle limit. The drying temperature was truncated to `8` where the passage states `80 °C`. The model labeled the pellets and granules as waste and omitted the recovered form. Normalization retained these errors. | 10.45 s |
| Measured flow | Identified PP and preserved both directions and their relationship to increasing cycle count. Unstated fields stayed blank. | 8.97 s |
| Caption only | Left all unsupported fields blank. | 7.54 s |

The model can draft evidence for manual checking. Live recommendations remain outside this pilot. Before using generated claims in a decision, verify units and values against source spans, check the material and process roles, and evaluate on additional papers outside these prompt-development cases.

## Paper review follow-up

The [source-selection extractor](PAPER_REVIEW.md) was rerun on these three cases. It preserved the four-hour drying duration and 80 °C temperature, selected the sentence naming the reprocessed granules, and left the waste origin blank. It retained both measured trends with cycle count and left the caption case empty. These are regressions on the original pilot passages. They do not establish accuracy on independent papers.
