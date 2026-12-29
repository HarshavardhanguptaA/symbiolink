# Paper review

Open **Scientific evidence → Review paper findings** in the workspace. The page shows seven draft findings from two polypropylene papers. Each draft links to the publication, identifies the source section or figures, and shows the passage supplied to Ollama. Those passages are curated paraphrases of the papers.

| Paper | Draft findings | Source |
|---|---|---|
| Huang and Peng, 2021 | Grade PP-6331, drying at 80 °C for four hours, the repeated recycling process, and the recovered granules | [Material Preparation, section 2.1](https://www.mdpi.com/2071-1050/13/19/11085) |
| Zheng et al., 2025 | Polypropylene and the two measured trends in melt flow index and peak nozzle pressure | [Results, figures 5 and 12](https://www.mdpi.com/2673-4591/92/1/88) |

Choose **Source checked** after comparing a finding with the original paper, then select **Approve** to release it for this classroom workspace. **Needs correction** flags discrepancies, **Pending review** reopens a finding, and **Withdraw approval** returns it to Source checked. Each change takes effect on the next analysis. A change to the passage, finding, or provenance starts a fresh review.

Review decisions are saved in local SQLite and scoped to the browser session cookie. Existing Phase 4 browser-only marks need a new source check in the approval workflow. Review writes are available through the loopback development app. The Phase 5 classroom approval has no production reviewer identity or organization-wide scope.

## Recommendations

Run **AI Matching** or **Internal recovery** for a recorded polypropylene injection-molding stream with a positive monthly quantity. Approve **Reprocessing** from Huang and Peng to unlock the conditional PP regrind trial. Other approved findings from the two papers may then appear as supporting context, with their original paper links and locators. The trial still requires facility and material validation. Receiver fit and end-use suitability require separate evidence.

`GET /api/evidence` returns only current approved findings for the browser session. `POST /api/recommend` returns an empty recommendation list and an explanation when the scope or required approval is missing. Legacy seed citations are outside this approval workflow. Serve the frontend and API through the same origin, as the local Vite proxy does.

## Extraction and staging

Ollama selects numbered sentences. The extractor returns the original sentence text for every selected claim so values and units survive unchanged. The polypropylene pilot adds checks for explicit material, recovered form, scrap origin, physical reprocessing and end use. Its measured trend checks cover melt flow index and peak nozzle pressure. The role labels remain draft judgments for the reviewer to check.

The read-only `GET /api/evidence/drafts` endpoint validates the staged finding text against each passage and supplies a content revision for review tracking. Review status is read and changed through `/api/evidence/reviews`. The [draft file](../data/research_drafts/pp_papers.json) holds source passages. The approval database records decisions separately.

From `backend/`, run `python -X utf8 -m app.evaluation.stage_paper_drafts` with local Ollama to print an updated draft file to standard output. Compare the result with the paper before updating the staged file. Run `python -X utf8 -m app.evaluation.extraction_pilot` to reproduce the separate three-case evaluation.
