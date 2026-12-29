import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  WorkspaceEmpty,
  WorkspaceError,
  WorkspaceLoading,
  WorkspacePageHeader,
} from "../../components/workspace/WorkspaceUI";

type Draft = {
  id: string;
  revision: string;
  title: string;
  doi: string;
  locator: string;
  source: string;
  license: string;
  passage: string;
  model: string;
  findings: { label: string; excerpt: string }[];
};

type Decision = "pending" | "checked" | "correction" | "approved";
type Review = { draft_id: string; revision: string; label: string; status: Decision };
type DraftState = { status: "loading" | "error" } | { status: "ready"; drafts: Draft[] };

function reviewKey(draftId: string, revision: string, label: string) {
  return JSON.stringify([draftId, revision, label]);
}

async function loadList<T>(url: string, signal: AbortSignal): Promise<T[]> {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error("Paper review unavailable");
  const data = await response.json();
  if (!Array.isArray(data)) throw new Error("Invalid paper review list");
  return data;
}

export function PaperReview() {
  const [view, setView] = useState<DraftState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);
  const [decisions, setDecisions] = useState<Record<string, Decision>>({});
  const [saveError, setSaveError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    Promise.all([
      loadList<Draft>("/api/evidence/drafts", controller.signal),
      loadList<Review>("/api/evidence/reviews", controller.signal),
    ])
      .then(([drafts, reviews]) => {
        if (controller.signal.aborted) return;
        setDecisions(Object.fromEntries(reviews.map((review) => [
          reviewKey(review.draft_id, review.revision, review.label), review.status,
        ])));
        setView({ status: "ready", drafts });
      })
      .catch(() => {
        if (!controller.signal.aborted) setView({ status: "error" });
      });
    return () => controller.abort();
  }, [attempt]);

  async function review(draft: Draft, label: string, status: Decision) {
    setSaving(true);
    setSaveError("");
    try {
      const response = await fetch("/api/evidence/reviews", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ draft_id: draft.id, revision: draft.revision, label, status }),
      });
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(typeof body?.detail === "string" ? body.detail : "The review could not be saved.");
      }
      setDecisions((previous) => ({ ...previous, [reviewKey(draft.id, draft.revision, label)]: status }));
    } catch (error) {
      setSaveError(error instanceof Error ? error.message : "The review could not be saved.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        title="Paper review"
        description="Compare each finding with its paper, mark the source checked, then approve it for recommendations in this browser."
        actions={<Link className="ws-btn ws-btn--secondary" to="/app/ai-matching">Run AI Matching</Link>}
      />
      {saveError && <p role="alert">{saveError}</p>}
      {view.status === "loading" && (
        <div role="status"><WorkspaceLoading message="Loading paper drafts…" /></div>
      )}
      {view.status === "error" && (
        <WorkspaceError
          title="Paper drafts unavailable"
          description="The research drafts could not be loaded."
          onRetry={() => {
            setView({ status: "loading" });
            setAttempt((value) => value + 1);
          }}
        />
      )}
      {view.status === "ready" && (view.drafts.length ? view.drafts.map((draft) => (
        <article className="ws-panel ws-paper-card" key={draft.id}>
          <header className="ws-paper-card__header">
            <h2>{draft.title}</h2>
            <p>{draft.locator}</p>
            <div className="ws-paper-card__sources">
              <a className="underline" href={draft.source} target="_blank" rel="noreferrer">Read paper ({draft.doi})</a>
              <a className="underline" href={draft.license} target="_blank" rel="noreferrer">Source license</a>
              <span>Extracted with {draft.model}</span>
            </div>
          </header>
          <details className="ws-paper-card__passage">
            <summary className="cursor-pointer font-semibold">Passage supplied to the model</summary>
            <p className="mt-2">{draft.passage}</p>
          </details>
          {draft.findings.length ? (
            <ul className="ws-paper-card__findings">
              {draft.findings.map((finding) => {
                const decision = decisions[reviewKey(draft.id, draft.revision, finding.label)] ?? "pending";
                return (
                  <li key={finding.label} className="ws-paper-card__finding">
                    <div>
                      <h3>{finding.label}</h3>
                      <p>{finding.excerpt}</p>
                    </div>
                    <div className="flex flex-wrap items-start gap-2">
                      <select
                        className="p-2 text-sm"
                        data-status={decision}
                        aria-label={`Review ${finding.label} in ${draft.locator}`}
                        disabled={saving}
                        value={decision}
                        onChange={(event) => void review(draft, finding.label, event.target.value as Decision)}
                      >
                        <option value="pending">Pending review</option>
                        <option value="checked">Source checked</option>
                        <option value="correction">Needs correction</option>
                        {decision === "approved" && <option value="approved" disabled>Approved</option>}
                      </select>
                      {decision === "checked" && (
                        <button
                          type="button"
                          className="ws-btn ws-btn--primary"
                          disabled={saving}
                          aria-label={`Approve ${finding.label} in ${draft.locator}`}
                          onClick={() => void review(draft, finding.label, "approved")}
                        >
                          Approve
                        </button>
                      )}
                      {decision === "approved" && (
                        <button
                          type="button"
                          className="ws-btn ws-btn--secondary"
                          disabled={saving}
                          aria-label={`Withdraw approval for ${finding.label} in ${draft.locator}`}
                          onClick={() => void review(draft, finding.label, "checked")}
                        >
                          Withdraw approval
                        </button>
                      )}
                    </div>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p>No findings were extracted from this passage.</p>
          )}
        </article>
      )) : (
        <WorkspaceEmpty title="No paper drafts" description="The review collection is empty." />
      ))}
    </div>
  );
}
