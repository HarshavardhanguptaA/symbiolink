# Screen contracts

P0 is required before pilot, P1 improves exploration and repeat use, P2 depends on measured outcomes. Routes are defined once in the [sitemap](APPLICATION_SITEMAP.md). Each row specifies the target data and interaction followed by current coverage. No model dependency unless identified in services.

|Screen|User and purpose|Components and inputs|Action → output or destination|Data and services|Empty state|Today|Priority|
|---|---|---|---|---|---|---|---|
|Dashboard|Manager — Review material flows and opportunities|Flow totals, queue, period filter|Select period → open waste|Profile aggregates, decision summaries|Create profile|Partial, local sums|P1|
|Industry Profile|Owner — Describe facility|Editor for name, sector, location, capacity, unit|Save → capabilities|Tenant profile|Start onboarding|Local editor|P0|
|Products and Processes|Engineer — Connect inputs to production|Product table, process selector, grade allocation, volume and unit|Map → raw materials|Products, processes, grades|Add product|Partial, mapping in onboarding|P0|
|Raw Materials|Buyer — Document consumed inputs|Inventory editor for family, grade, supplier, amount, period, unit|Link grade → product|Inventory, family catalog|Add input|Local inventory|P0|
|Waste Streams|Operator — Characterize a lot|Lot form for product, origin, form, composition, history, quantity, period, contaminants, measurements|Save stream → analyze|Waste, properties, decision request|Add stream|Partial local form|P0|
|Material Demands|Buyer — Specify acceptance envelope|Demand editor for grade, min/max, period, forms, process, limits, application, expiry|Save privately or consent → network|Demand and consent service|Define demand|Onboarding only|P0|
|Manufacturing Capabilities|Engineer — Qualify equipment|Equipment list, process, method, throughput, unit, restrictions|Save → internal recovery|Capabilities and methods|Add machine|Planned|P0|
|AI Recommendations|Engineer — Compare decisions for selected stream|Stream and mode controls, missing fields, status list|Run → decision detail|v1 retrieval, gates and ranking|Select lot or resolve gaps|Network heuristic today|P0|
|Internal Recovery|Process engineer — Assess own reuse|Target product and line picker, check matrix|Compare paths → validation|v1 plus own capabilities|Specify target line|PP detail demo only|P0|
|Industrial Symbiosis|Planner — Find eligible receivers|Demand cards, region, industry, material filters|Select demand → detail|Consented projections and v1 receiver checks|No eligible demand, show exclusions|Partial demo list|P0|
|Decision Detail|Reviewer — Inspect one result|Waste and demand IDs, checks, evidence, risks, action panel|Save or open evidence → review|Decision trace and grounded explanation|Choose result|Demo or first API item|P0|
|Transformation Explorer|Engineer — Trace conversion steps|Input and output selectors, ordered steps, requirements|Inspect method → evidence|Pathway graph lookup|No reviewed pathway|Planned|P1|
|Material Library|Engineer — Inspect grade-specific facts|Family and grade search, property ranges, method filter|Compare conditions → process tab|Verified properties|No verified measurement|Planned|P1|
|Manufacturing Process Library|Engineer — Review process requirements|Process search, waste classes, constraints|Select waste → explorer|Process catalog|Request process review|Planned|P1|
|Research and Evidence|Reviewer — Audit claim sources|Claim list, DOI, grade and quality filters, locator drawer|Inspect limitations → detail|Rights-filtered evidence, optional hybrid search|No supporting record|Collection fetch|P0|
|Industry data|Student or reviewer — Inspect public manufacturer figures|Manufacturer filter, historical metrics, reported units and source links|Filter observations → open source|Read-only public observations CSV endpoint|Dataset unavailable with retry|Local CSV|P1|
|Saved Recommendations|Planner — Revisit decisions|Saved list, tag and version filters|Reopen or rerun → detail|Tenant snapshots|Save a decision|Planned|P1|
|Validation and Feedback|Reviewer — Record technical disposition|Assessment, lab method, results, trial notes, decision, outcome|Append review → saved history|Validation and feedback log|Begin assessment|Console demo only|P0|
|Impact and Analytics|Manager — Measure realized recovery|Period, baseline, unit, confirmed mass and costs table|Inspect basis → validation|Confirmed outcomes and ledger|Await verified outcomes|Planned|P2|
|Settings|Owner — Control privacy and account|Consent toggles, expiry, session and draft controls|Revoke → profile|Identity and grants|Default private|Partial local controls|P0|

## State behavior for each row

During reads show a labelled skeleton for the named table, editor or panel. Preserve filters and last revision during refresh. For each editor keep drafts on failure, show inline field errors and a focused summary, disable duplicate submission and confirm persistence only after acknowledgement. On access loss clear private content and request sign-in. Failed reads offer retry with a request ID. Never render an empty state on a network error.

For intelligence screens announce retrieval, checking and explanation stages. Separate no match, missing information, stale inputs and service outage. Evidence and library screens display metadata only when reuse rights are unclear. Suppress impact totals when baselines or units differ. Keep the existing dark navigation and brand accents. Provide a keyboard drawer on mobile, text status alongside color, labelled units, visible focus and stacked cards for wide matrices.

## Implemented Phase 1.5 navigation

The public site uses a modal index. Material library opens /app/library, where a family selection updates the material query parameter. The demand overview at /app/demands opens onboarding step six for edits. Internal recovery and external opportunities share /app/opportunities and accept a mode query parameter. The evidence list opens a study in place. The dashboard links to these work areas. Library entries are descriptive family views. Grade measurements, verified pathways and production demand approval still require reviewed datasets and services.
