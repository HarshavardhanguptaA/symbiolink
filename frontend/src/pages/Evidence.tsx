import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Action, PageHeader } from "../components/Editorial";
type RecordRow = {
  _id: string;
  title?: string;
  authors?: string[];
  publication_year?: number;
  doi?: string;
  url?: string;
  materials?: string[];
  transformations?: string[];
  key_findings?: string[];
  limitations?: string[];
  abstract_or_summary?: string;
  source_type?: string;
};
export function Evidence() {
  const [params] = useSearchParams(),
    [q, setQ] = useState(params.get("material") || ""),
    [rows, setRows] = useState<RecordRow[]>([]),
    [status, setStatus] = useState("loading"),
    [focus, setFocus] = useState<RecordRow | null>(null),
    [attempt, retry] = useState(0);
  const drawer = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const cancel = new AbortController();
    fetch("/api/evidence", { signal: cancel.signal })
      .then(async (r) => {
        if (!r.ok) throw Error();
        const data = await r.json();
        if (!Array.isArray(data)) throw Error();
        setRows(data);
        setStatus("ready");
      })
      .catch(() => {
        if (!cancel.signal.aborted) setStatus("error");
      });
    return () => cancel.abort();
  }, [attempt]);
  useEffect(() => {
    if (focus) drawer.current?.showModal();
  }, [focus]);
  const results = rows.filter((r) =>
    [r.title, r.doi, ...(r.authors || []), ...(r.materials || [])]
      .join(" ")
      .toLowerCase()
      .includes(q.toLowerCase()),
  );
  return (
    <>
      <PageHeader section="Knowledge" title="Scientific evidence">
        Inspect the source papers and limitations for findings approved in this browser.
      </PageHeader>
      <Action to="/app/scientific-evidence/review" quiet>
        Review paper findings
      </Action>
      <div className="filters">
        <label>
          Search studies
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Title, material, author or DOI"
          />
        </label>
      </div>
      {status === "loading" ? (
        <p role="status">Loading evidence…</p>
      ) : status === "error" ? (
        <p role="alert">
          Evidence could not be retrieved.{" "}
          <button
            className="textlink"
            onClick={() => {
              setStatus("loading");
              retry((n) => n + 1);
            }}
          >
            Retry
          </button>
        </p>
      ) : !results.length ? (
        <p>No matching approved findings.</p>
      ) : (
        results.map((r) => (
          <article className="study" key={r._id}>
            <small>
              {r.materials?.join(" · ")} /{" "}
              {r.publication_year || "Year unavailable"}
            </small>
            <h2>{r.title || "Untitled record"}</h2>
            {r.key_findings?.[0] && <p>{r.key_findings[0]}</p>}
            <p>{r.authors?.join(", ")}</p>
            <button className="textlink" onClick={() => setFocus(r)}>
              Inspect study ↗
            </button>
          </article>
        ))
      )}
      <dialog
        ref={drawer}
        className="drawer"
        aria-labelledby="study-title"
        onClose={() => setFocus(null)}
      >
        {focus && (
          <>
            <button onClick={() => drawer.current?.close()} className="action">
              Close
            </button>
            <PageHeader
              section={focus.source_type || "Stored evidence"}
              title="Study record"
            />
            <h2 id="study-title">{focus.title}</h2>
            <p>
              {focus.authors?.join(", ")} · {focus.publication_year}
            </p>
            {[
              ["Transformation context", focus.transformations],
              ["Reported findings", focus.key_findings],
              ["Limitations", focus.limitations],
            ].map(([label, values]) => (
              <section key={String(label)}>
                <h3>{label}</h3>
                {Array.isArray(values) && values.length ? (
                  values.map((v) => <p key={v}>{v}</p>)
                ) : (
                  <p>Unavailable in this record.</p>
                )}
              </section>
            ))}
            <p>
              Approved paper finding. Facility-specific engineering validation required.
            </p>
            {focus.doi && /^10\.\d+\//.test(focus.doi) ? (
              <a
                className="textlink"
                href={"https://doi.org/" + focus.doi}
                target="_blank"
                rel="noreferrer"
              >
                Original publication ↗
              </a>
            ) : (
              focus.url?.startsWith("https://") && (
                <a className="textlink" href={focus.url}>
                  Source publication ↗
                </a>
              )
            )}
          </>
        )}
      </dialog>
    </>
  );
}
