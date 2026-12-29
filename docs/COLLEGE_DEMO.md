# SymbioLink college demo

The demo follows one polypropylene injection-molding scrap stream through paper extraction, human approval, and a cited recommendation for a controlled trial. The two papers cover laboratory studies. Facility grade, contamination, equipment and end-use requirements still need engineering validation.

## Start the preview

With Python 3.11 and Node 24 available, install the backend and frontend dependencies once using the [project README](../README.md). For the live extraction step, have Ollama running with `qwen3:4b-instruct` already available.

Start the backend in PowerShell from the repository root.

```powershell
cd backend
$env:APP_ENV = 'development'
$env:OFFLINE_DEMO = 'true'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal from the repository root, start the frontend.

```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

The app uses the staged paper findings, SQLite approvals, and the browser demo profile. In offline demo mode it skips Firestore receiver lookups. The app can present approved findings and run the pilot recommendation with Ollama stopped. The original publisher pages require internet access, so open them ahead of the presentation if venue Wi-Fi is uncertain.

## Present the flow

1. **Extract.** From `backend/`, run `python -X utf8 -m app.evaluation.stage_paper_drafts` to show the two papers' regenerated findings. Point out how the source sentence retains `80 °C` and `4 h`. The command prints a staging preview. The browser serves the checked-in copy of those same findings.
2. **Show the gate.** Open [Paper review](http://127.0.0.1:5173/app/scientific-evidence/review) and start with **Reprocessing** from Huang and Peng set to **Pending review**. Follow **Run AI Matching**, load the demo facility if the workspace is empty, select the PP scrap stream, and run the analysis. The service explains which approval is missing.
3. **Review and approve.** Back in **Paper review**, open the Huang and Peng source at section 2.1. Mark **Reprocessing** as **Source checked**, then **Approve**. For a second citation, do the same for **Melt flow index** from Zheng et al., section 3, Figure 5.
4. **Show the result.** Run AI Matching again. **Evaluate a controlled PP regrind trial** shows the approved excerpts and source links. Use the links to identify the supporting section or figure in each paper. Explain the remaining lot and engineering checks.
5. **Show withdrawal.** Select **Withdraw approval** on the Reprocessing finding and rerun matching. The recommendation disappears. Use **Pending review** to reset the demo for another run.

The [industry data page](http://127.0.0.1:5173/app/industry-data) can introduce the project with its six historical manufacturer observations before the paper walkthrough.

## Rehearse before presenting

From `backend/`, run `python -X utf8 -m app.evaluation.demo_rehearsal`. It reruns both passages through local Ollama, checks that the results match the staged revisions, and exercises source checking, approval, both paper links, browser isolation, and withdrawal through FastAPI. It uses an isolated temporary review database. The presentation browser's approvals remain untouched.
