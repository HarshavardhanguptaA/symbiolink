import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useProfile } from "../../context/ProfileContext";
import { analyzeWaste } from "../../services/api";
import type { RecommendationCandidate } from "../../types";
import { ApprovedPaperFindings } from "../../components/ApprovedPaperFindings";
import { classifyMaterialScope, SUPPORTED_POLYMERS } from "../../utils/materialScope";
import {
  PrimaryButton,
  SecondaryButton,
  StatusIndicator,
  WorkspaceEmpty,
  WorkspaceError,
  WorkspaceLoading,
  WorkspacePageHeader,
} from "../../components/workspace/WorkspaceUI";

type TabId = "overview" | "internal" | "external" | "evidence" | "history";

interface NetworkFacility {
  facility_id: string;
  company_name: string;
  industry_sector: string;
  city: string;
  state: string;
  material_demands: Array<{
    id: string;
    material: string;
    required_quantity_min: number;
    required_quantity_max: number;
    unit: string;
    acceptable_forms?: string[];
    acceptable_processing_states?: string[];
    processing_requirements?: string[];
    max_contamination?: string;
    intended_application?: string;
  }>;
}

interface EvidenceRecord {
  _id: string;
  title?: string;
  authors?: string[];
  publication_year?: number;
  doi?: string;
  url?: string;
  locator?: string;
  materials?: string[];
  key_findings?: string[];
  limitations?: string[];
}

interface AnalysisHistoryEntry {
  timestamp: string;
  wasteName: string;
  material: string;
  pathwayCount: number;
  status: string;
}

export function WorkspaceAiMatching({
  initialTab = "overview",
}: {
  initialTab?: TabId;
}) {
  const { profile, loadDemo } = useProfile();
  const [params, setParams] = useSearchParams();
  const modeParam = params.get("mode");
  const wasteParam = params.get("waste_id") || "";

  const resolvedInitialTab: TabId =
    modeParam === "internal"
      ? "internal"
      : modeParam === "external"
        ? "external"
        : initialTab;

  const [activeTab, setActiveTab] = useState<TabId>(resolvedInitialTab);
  const [selectedWasteId, setSelectedWasteId] = useState<string>(wasteParam);

  const [analysisStatus, setAnalysisStatus] = useState<
    "idle" | "loading" | "ready" | "error"
  >("idle");
  const [analysisError, setAnalysisError] = useState("");
  const [recommendations, setRecommendations] = useState<RecommendationCandidate[]>([]);
  const [analysisReason, setAnalysisReason] = useState<string | null>(null);
  const [history, setHistory] = useState<AnalysisHistoryEntry[]>(() => {
    try {
      const saved = sessionStorage.getItem("symbiolink_analysis_history");
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });

  const [demands, setDemands] = useState<NetworkFacility[]>([]);
  const [demandsStatus, setDemandsStatus] = useState<"loading" | "ready" | "error">("loading");

  const [evidence, setEvidence] = useState<EvidenceRecord[]>([]);
  const [evidenceStatus, setEvidenceStatus] = useState<"loading" | "ready" | "error">("loading");

  useEffect(() => {
    if (wasteParam) setSelectedWasteId(wasteParam);
  }, [wasteParam]);

  useEffect(() => {
    fetch("/api/network/demands")
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((d) => {
        setDemands(Array.isArray(d) ? d : []);
        setDemandsStatus("ready");
      })
      .catch(() => setDemandsStatus("error"));

    fetch("/api/evidence")
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((d) => {
        setEvidence(Array.isArray(d) ? d : []);
        setEvidenceStatus("ready");
      })
      .catch(() => setEvidenceStatus("error"));
  }, []);

  const activeWaste =
    profile.waste_streams.find((w) => w.id === selectedWasteId) ||
    profile.waste_streams[0];

  const scope = classifyMaterialScope(activeWaste?.material);

  const handleWasteChange = (id: string) => {
    setSelectedWasteId(id);
    setAnalysisStatus("idle");
    setRecommendations([]);
    setAnalysisError("");
    const next = new URLSearchParams(params);
    next.set("waste_id", id);
    setParams(next, { replace: true });
  };

  const runAnalysis = async () => {
    if (!activeWaste || !scope.supported) return;
    setAnalysisStatus("loading");
    setAnalysisError("");
    try {
      const res = await analyzeWaste({
        industry: profile.industry_sector || "Plastic Manufacturing",
        process: activeWaste.source_process,
        material: scope.normalizedFamily || activeWaste.material,
        waste_type: activeWaste.physical_form || activeWaste.name,
        quantity_kg_month: Number(activeWaste.quantity) || 0,
        location: profile.location || "Unspecified",
      });
      const list = Array.isArray(res?.recommendations) ? res.recommendations : [];
      setRecommendations(list);
      setAnalysisReason(res.reason);
      setAnalysisStatus("ready");

      const entry: AnalysisHistoryEntry = {
        timestamp: new Date().toLocaleTimeString(),
        wasteName: activeWaste.name,
        material: scope.normalizedFamily || activeWaste.material,
        pathwayCount: list.length,
        status: list.length > 0 ? "Pathways returned" : "No verified pathways",
      };
      const nextHistory = [entry, ...history].slice(0, 10);
      setHistory(nextHistory);
      try {
        sessionStorage.setItem("symbiolink_analysis_history", JSON.stringify(nextHistory));
      } catch {
        // ignore storage quota errors
      }
    } catch {
      setAnalysisStatus("error");
      setAnalysisError(
        "Unable to reach /api/recommend. Ensure the FastAPI backend is running on port 8000.",
      );
    }
  };

  const missingFields: string[] = [];
  if (activeWaste) {
    if (!activeWaste.material?.trim()) missingFields.push("Polymer family");
    if (!activeWaste.source_process?.trim()) missingFields.push("Source process");
    if (!activeWaste.quantity || activeWaste.quantity <= 0)
      missingFields.push("Positive monthly quantity");
    if (!activeWaste.contamination?.trim())
      missingFields.push("Contamination level");
  }

  const compatibleReceivers =
    activeWaste && scope.supported && scope.normalizedFamily
      ? demands.flatMap((fac) =>
          (fac.material_demands || [])
            .filter((d) =>
              d.material
                .toUpperCase()
                .includes(scope.normalizedFamily as string),
            )
            .map((demand) => {
              const qty = Number(activeWaste.quantity) || 0;
              const volumeFit =
                qty >= demand.required_quantity_min &&
                qty <= demand.required_quantity_max
                  ? "PASS"
                  : qty > demand.required_quantity_max
                    ? "EXCEEDS MAX"
                    : "BELOW MIN";
              return { fac, demand, volumeFit };
            }),
        )
      : [];

  const relevantEvidence =
    scope.normalizedFamily
      ? evidence.filter((ev) =>
          (ev.materials || []).some((m) =>
            m.toUpperCase().includes(scope.normalizedFamily as string),
          ),
        )
      : [];

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        section="Intelligence"
        title="AI Matching"
        description="Evaluate a polypropylene injection-molding recovery trial using approved paper findings."
        actions={
          <Link to="/app/waste-streams" className="ws-btn ws-btn--secondary">
            Manage waste streams
          </Link>
        }
      />

      {profile.waste_streams.length === 0 ? (
        <WorkspaceEmpty
          title="No waste streams recorded"
          description="Load the sample polypropylene stream or record one in your facility profile."
          action={
            <div className="flex flex-wrap gap-3">
              {!profile.company_name && <PrimaryButton onClick={loadDemo}>Load demo facility</PrimaryButton>}
              <Link to="/app/waste-streams" className="ws-btn ws-btn--primary">
                Record waste stream
              </Link>
              <Link to="/onboarding" className="ws-btn ws-btn--secondary">
                Open onboarding
              </Link>
            </div>
          }
        />
      ) : (
        <>
          {/* Waste Stream Selection & Analysis Controls */}
          <section className="ws-panel space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
              <div className="md:col-span-2 ws-field">
                <label className="ws-field__label" htmlFor="ws-waste-select">
                  Selected waste stream lot
                </label>
                <select
                  id="ws-waste-select"
                  value={activeWaste?.id || ""}
                  onChange={(e) => handleWasteChange(e.target.value)}
                  className="p-2.5 text-sm font-medium"
                >
                  {profile.waste_streams.map((w) => (
                    <option key={w.id} value={w.id}>
                      {w.name || "Unnamed stream"} — {w.material || "Unspecified"} (
                      {w.quantity} kg/mo)
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex items-center gap-3">
                <PrimaryButton
                  onClick={runAnalysis}
                  disabled={!scope.supported || analysisStatus === "loading"}
                  className="w-full"
                >
                  {analysisStatus === "loading"
                    ? "Analysing..."
                    : "Analyse opportunities"}
                </PrimaryButton>
              </div>
            </div>

            {activeWaste && (
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4 pt-3 border-t border-border text-sm">
                <div>
                  <div className="ws-field__label">Material</div>
                  <div className="font-semibold mt-0.5">
                    {activeWaste.material || "Missing"}
                  </div>
                </div>
                <div>
                  <div className="ws-field__label">Scope Status</div>
                  <div className="mt-0.5">
                    {scope.status === "SUPPORTED" && (
                      <StatusIndicator tone="success">
                        Supported ({scope.normalizedFamily})
                      </StatusIndicator>
                    )}
                    {scope.status === "UNSUPPORTED" && (
                      <StatusIndicator tone="warning">
                        Unsupported material
                      </StatusIndicator>
                    )}
                    {scope.status === "MISSING" && (
                      <StatusIndicator tone="danger">
                        Missing polymer
                      </StatusIndicator>
                    )}
                  </div>
                </div>
                <div>
                  <div className="ws-field__label">Monthly Quantity</div>
                  <div className="font-semibold mt-0.5">
                    {activeWaste.quantity > 0
                      ? `${activeWaste.quantity} kg/month`
                      : "Missing / 0"}
                  </div>
                </div>
                <div>
                  <div className="ws-field__label">Source Process</div>
                  <div className="font-semibold mt-0.5">
                    {activeWaste.source_process || "Unspecified"}
                  </div>
                </div>
                <div>
                  <div className="ws-field__label">Contamination / State</div>
                  <div className="font-semibold mt-0.5">
                    {activeWaste.contamination || "Unspecified"} ·{" "}
                    {activeWaste.processing_status}
                  </div>
                </div>
              </div>
            )}

            {!scope.supported && (
              <div
                className="p-3.5 rounded border border-warning/40 bg-warning-bg text-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                role="status"
              >
                <div>
                  <strong>Material outside current polymer scope:</strong>{" "}
                  {scope.reason}
                </div>
                <Link
                  to="/app/waste-streams"
                  className="ws-btn ws-btn--secondary shrink-0"
                >
                  Update waste stream
                </Link>
              </div>
            )}

            {scope.supported && missingFields.length > 0 && (
              <div className="p-3 rounded border border-border bg-background text-xs text-secondary">
                <strong>Missing technical fields:</strong>{" "}
                {missingFields.join(", ")}. Complete these in{" "}
                <Link to="/app/waste-streams" className="text-brand font-semibold hover:underline">
                  Waste streams
                </Link>{" "}
                before engineering review.
              </div>
            )}
          </section>

          {/* Analysis Tabs */}
          <div className="ws-tabs" role="tablist" aria-label="Analysis views">
            {(
              [
                ["overview", "Overview"],
                ["internal", "Internal recovery"],
                ["external", `External reuse (${compatibleReceivers.length})`],
                ["evidence", `Scientific evidence (${relevantEvidence.length})`],
                ["history", `Analysis history (${history.length})`],
              ] as const
            ).map(([id, label]) => (
              <button
                key={id}
                type="button"
                role="tab"
                aria-selected={activeTab === id}
                className={`ws-tab ${activeTab === id ? "is-active" : ""}`}
                onClick={() => setActiveTab(id)}
              >
                {label}
              </button>
            ))}
          </div>

          {/* Tab Content */}
          {activeTab === "overview" && (
            <div className="space-y-4">
              {analysisStatus === "idle" && (
                <WorkspaceEmpty
                  title="Ready for deterministic & backend evaluation"
                  description={
                    scope.supported
                      ? `Click "Analyse opportunities" above to query /api/recommend for ${activeWaste?.name}.`
                      : `Analysis is paused because "${activeWaste?.material || "unspecified"}" is outside the supported polymer scope (${SUPPORTED_POLYMERS.join(", ")}).`
                  }
                />
              )}
              {analysisStatus === "loading" && (
                <WorkspaceLoading message="Querying /api/recommend for transformation pathways..." />
              )}
              {analysisStatus === "error" && (
                <WorkspaceError
                  title="Backend analysis failed"
                  description={analysisError}
                  onRetry={runAnalysis}
                />
              )}
              {analysisStatus === "ready" && recommendations.length === 0 && (
                <WorkspaceEmpty
                  title="No recommendation"
                  description={analysisReason ?? "Approved findings are unavailable for this stream."}
                  action={<Link className="underline" to="/app/scientific-evidence/review">Open paper review</Link>}
                />
              )}
              {analysisStatus === "ready" && recommendations.length > 0 && (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <h2 className="text-base font-bold">
                      Backend Pathway Results ({recommendations.length})
                    </h2>
                    <StatusIndicator tone="info">
                      Rule-based Prototype Output
                    </StatusIndicator>
                  </div>
                  {recommendations.map((rec) => (
                    <div key={rec.pathway_id} className="ws-panel space-y-2">
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <h3 className="text-base font-bold">
                          {rec.pathway_name}
                        </h3>
                        <StatusIndicator tone="neutral">
                          {rec.compatibility_status || "Engineering review required"}
                        </StatusIndicator>
                      </div>
                      <p className="text-sm text-secondary">
                        {rec.explanation ||
                          "Requires sample testing and process-engineering validation."}
                      </p>
                      <ApprovedPaperFindings findings={rec.research_evidence} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === "internal" && (
            <div className="ws-panel space-y-4">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <h2 className="text-base font-bold">In-Plant Recovery Assessment</h2>
                <Link
                  to="/app/internal-recovery"
                  className="text-xs font-semibold text-brand hover:underline"
                >
                  Open dedicated Internal Recovery workspace →
                </Link>
              </div>
              <p className="text-sm text-secondary">
                Evaluates whether <strong>{activeWaste?.name}</strong> can be
                re-incorporated into your facility&apos;s own production lines.
                Equipment capability records are currently unavailable in local
                profile state, so physical trial runs and melt-flow testing are
                mandatory.
              </p>
              {analysisStatus === "ready" && recommendations.length > 0 ? (
                <div className="space-y-2">
                  {recommendations.map((r) => (
                    <div
                      key={r.pathway_id}
                      className="p-3 border border-border rounded bg-background text-sm"
                    >
                      <strong>{r.pathway_name}</strong>
                      <p className="text-secondary mt-1">{r.explanation}</p>
                      <ApprovedPaperFindings findings={r.research_evidence} />
                    </div>
                  ))}
                </div>
              ) : analysisStatus === "ready" ? (
                <WorkspaceEmpty
                  title="No recommendation"
                  description={analysisReason ?? "Approved findings are unavailable for this stream."}
                />
              ) : (
                <SecondaryButton
                  onClick={runAnalysis}
                  disabled={!scope.supported || analysisStatus === "loading"}
                >
                  Run backend check for internal pathways
                </SecondaryButton>
              )}
            </div>
          )}

          {activeTab === "external" && (
            <div className="space-y-4">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <h2 className="text-base font-bold">
                  External Receiver Candidates ({compatibleReceivers.length})
                </h2>
                <StatusIndicator tone="demo">
                  Public Demo Network Data
                </StatusIndicator>
              </div>
              {demandsStatus === "loading" && (
                <WorkspaceLoading message="Loading demo receiver demands from Firestore..." />
              )}
              {demandsStatus === "error" && (
                <WorkspaceError description="Could not reach /api/network/demands." />
              )}
              {demandsStatus === "ready" && compatibleReceivers.length === 0 && (
                <WorkspaceEmpty
                  title="No compatible receiver demands"
                  description={
                    scope.supported
                      ? `No demo receivers in Firestore currently request ${scope.normalizedFamily}.`
                      : "Select a supported polymer stream to compare against external receiver demands."
                  }
                />
              )}
              {demandsStatus === "ready" && compatibleReceivers.length > 0 && (
                <div className="ws-table-wrap">
                  <table className="ws-table">
                    <thead>
                      <tr>
                        <th>Receiver (Demo)</th>
                        <th>Location</th>
                        <th>Requested Material</th>
                        <th>Volume Band</th>
                        <th>Volume Check</th>
                        <th>Max Contamination</th>
                      </tr>
                    </thead>
                    <tbody>
                      {compatibleReceivers.map(({ fac, demand, volumeFit }, i) => (
                        <tr key={`${fac.facility_id}-${i}`}>
                          <td>
                            <div className="font-semibold">{fac.company_name}</div>
                            <div className="text-xs text-secondary">
                              {fac.industry_sector}
                            </div>
                          </td>
                          <td>
                            {fac.city}
                            {fac.state ? `, ${fac.state}` : ""}
                          </td>
                          <td>{demand.material}</td>
                          <td>
                            {demand.required_quantity_min}–
                            {demand.required_quantity_max} {demand.unit}
                          </td>
                          <td>
                            <StatusIndicator
                              tone={volumeFit === "PASS" ? "success" : "warning"}
                            >
                              {volumeFit}
                            </StatusIndicator>
                          </td>
                          <td>{demand.max_contamination || "Unspecified"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {activeTab === "evidence" && (
            <div className="space-y-4">
              {evidenceStatus === "loading" && (
                <WorkspaceLoading message="Loading scientific evidence records..." />
              )}
              {evidenceStatus === "error" && (
                <WorkspaceError description="Could not reach /api/evidence." />
              )}
              {evidenceStatus === "ready" && relevantEvidence.length === 0 && (
                <WorkspaceEmpty
                  title="No matching evidence records"
                  description="No stored evidence records matched the selected polymer family."
                />
              )}
              {evidenceStatus === "ready" && relevantEvidence.length > 0 && (
                <div className="space-y-3">
                  {relevantEvidence.map((ev) => (
                    <div key={ev._id} className="ws-panel space-y-1.5">
                      <div className="text-xs text-secondary font-mono">
                        {ev.publication_year || "Year n/a"} · {ev.doi || ev._id}
                      </div>
                      <h3 className="text-base font-bold">
                        {ev.title || "Untitled evidence record"}
                      </h3>
                      {ev.url && <a className="text-sm underline" href={ev.url} target="_blank" rel="noreferrer">{ev.locator || "Source paper"}</a>}
                      {ev.key_findings && ev.key_findings.length > 0 && (
                        <p className="text-sm text-secondary">
                          {ev.key_findings[0]}
                        </p>
                      )}
                      {ev.limitations && ev.limitations.length > 0 && (
                        <p className="text-xs text-secondary">
                          <strong>Limitations:</strong> {ev.limitations.join("; ")}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === "history" && (
            <div className="space-y-3">
              {history.length === 0 ? (
                <WorkspaceEmpty
                  title="No analyses run in this session"
                  description="Run an analysis from the Overview tab to record session history here."
                />
              ) : (
                <div className="ws-table-wrap">
                  <table className="ws-table">
                    <thead>
                      <tr>
                        <th>Time</th>
                        <th>Waste Stream</th>
                        <th>Material</th>
                        <th>Pathways</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {history.map((h, i) => (
                        <tr key={i}>
                          <td className="font-mono text-xs">{h.timestamp}</td>
                          <td className="font-semibold">{h.wasteName}</td>
                          <td>{h.material}</td>
                          <td>{h.pathwayCount}</td>
                          <td>{h.status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
