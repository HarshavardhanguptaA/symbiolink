import { useState } from "react";
import { Link } from "react-router-dom";
import { useProfile } from "../../context/ProfileContext";
import { classifyMaterialScope } from "../../utils/materialScope";
import { analyzeWaste } from "../../services/api";
import type { RecommendationCandidate } from "../../types";
import { ApprovedPaperFindings } from "../../components/ApprovedPaperFindings";
import {
  PrimaryButton,
  StatusIndicator,
  WorkspaceEmpty,
  WorkspaceError,
  WorkspaceLoading,
  WorkspacePageHeader,
} from "../../components/workspace/WorkspaceUI";

export function InternalRecovery() {
  const { profile } = useProfile();
  const [selectedId, setSelectedId] = useState(
    () => profile.waste_streams[0]?.id || "",
  );
  const [status, setStatus] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [results, setResults] = useState<RecommendationCandidate[]>([]);
  const [analysisReason, setAnalysisReason] = useState<string | null>(null);

  const activeWaste =
    profile.waste_streams.find((w) => w.id === selectedId) ||
    profile.waste_streams[0];
  const scope = classifyMaterialScope(activeWaste?.material);

  const processes = [
    ...new Set(
      profile.waste_streams.map((w) => w.source_process).filter(Boolean),
    ),
  ];

  const runInternalCheck = async () => {
    if (!activeWaste || !scope.supported) return;
    setStatus("loading");
    try {
      const res = await analyzeWaste({
        industry: profile.industry_sector || "Plastic Manufacturing",
        process: activeWaste.source_process,
        material: scope.normalizedFamily || activeWaste.material,
        waste_type: activeWaste.physical_form || activeWaste.name,
        quantity_kg_month: Number(activeWaste.quantity) || 0,
        location: profile.location || "Unspecified",
      });
      setResults(Array.isArray(res?.recommendations) ? res.recommendations : []);
      setAnalysisReason(res.reason);
      setStatus("ready");
    } catch {
      setStatus("error");
    }
  };

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        section="Intelligence"
        title="Internal recovery"
        description="Evaluate in-plant reuse of post-industrial scrap back into your own manufacturing lines, equipment, and products."
        actions={
          <Link to="/app/ai-matching" className="ws-btn ws-btn--secondary">
            Open unified AI Matching
          </Link>
        }
      />

      {profile.waste_streams.length === 0 ? (
        <WorkspaceEmpty
          title="No waste streams available"
          description="Record a waste stream first to evaluate internal in-plant recovery."
          action={
            <Link to="/app/waste-streams" className="ws-btn ws-btn--primary">
              Record waste stream
            </Link>
          }
        />
      ) : (
        <>
          <div className="ws-panel space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
              <div className="md:col-span-2 ws-field">
                <label className="ws-field__label" htmlFor="ir-select">
                  Select waste stream for in-plant reuse
                </label>
                <select
                  id="ir-select"
                  value={activeWaste?.id || ""}
                  onChange={(e) => {
                    setSelectedId(e.target.value);
                    setStatus("idle");
                    setResults([]);
                  }}
                  className="p-2.5 text-sm font-medium"
                >
                  {profile.waste_streams.map((w) => (
                    <option key={w.id} value={w.id}>
                      {w.name} ({w.material || "Unspecified"} · {w.quantity} kg/mo)
                    </option>
                  ))}
                </select>
              </div>
              <PrimaryButton
                onClick={runInternalCheck}
                disabled={!scope.supported || status === "loading"}
              >
                {status === "loading" ? "Checking..." : "Evaluate internal pathways"}
              </PrimaryButton>
            </div>

            {!scope.supported && (
              <div className="p-3 rounded border border-warning/40 bg-warning-bg text-sm">
                {scope.reason}
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="ws-panel space-y-2">
              <span className="ws-kicker">Facility Context</span>
              <h2 className="text-base font-bold">Processes &amp; Equipment</h2>
              <p className="text-sm text-secondary">
                <strong>Recorded source processes:</strong>{" "}
                {processes.length ? processes.join(", ") : "None recorded"}
              </p>
              <p className="text-sm text-secondary">
                <strong>Equipment capabilities:</strong> Detailed machine specs
                (screw/barrel tolerances, filtration, drying) are not recorded
                in the current profile schema—verify on the shop floor.
              </p>
            </div>
            <div className="ws-panel space-y-2">
              <span className="ws-kicker">Inventory Alignment</span>
              <h2 className="text-base font-bold">Linked Products &amp; Raw Materials</h2>
              <p className="text-sm text-secondary">
                <strong>Products ({profile.products.length}):</strong>{" "}
                {profile.products.map((p) => p.name).filter(Boolean).join(", ") ||
                  "None recorded"}
              </p>
              <p className="text-sm text-secondary">
                <strong>Raw materials ({profile.raw_materials.length}):</strong>{" "}
                {profile.raw_materials
                  .map((m) => `${m.name}${m.grade ? ` (${m.grade})` : ""}`)
                  .join(", ") || "None recorded"}
              </p>
            </div>
          </div>

          {status === "loading" && (
            <WorkspaceLoading message="Checking backend pathways for internal reuse..." />
          )}
          {status === "error" && (
            <WorkspaceError
              description="Could not reach /api/recommend. Ensure the FastAPI backend is running on port 8000."
              onRetry={runInternalCheck}
            />
          )}
          {status === "ready" && results.length === 0 && (
            <WorkspaceEmpty
              title="No recommendation"
              description={analysisReason ?? "Approved findings are unavailable for this stream."}
              action={<Link className="underline" to="/app/scientific-evidence/review">Open paper review</Link>}
            />
          )}
          {status === "ready" && results.length > 0 && (
            <div className="space-y-3">
              {results.map((r) => (
                <div key={r.pathway_id} className="ws-panel space-y-2">
                  <div className="flex items-center justify-between">
                    <h3 className="text-base font-bold">
                      {r.pathway_name}
                    </h3>
                    <StatusIndicator tone="info">
                      Sample Testing &amp; Engineering Approval Required
                    </StatusIndicator>
                  </div>
                  <p className="text-sm text-secondary">{r.explanation}</p>
                  <ApprovedPaperFindings findings={r.research_evidence} />
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
