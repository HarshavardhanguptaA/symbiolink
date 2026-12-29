import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useProfile } from "../../context/ProfileContext";
import { classifyMaterialScope } from "../../utils/materialScope";
import {
  StatusIndicator,
  WorkspaceEmpty,
  WorkspaceError,
  WorkspaceLoading,
  WorkspacePageHeader,
} from "../../components/workspace/WorkspaceUI";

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
    processing_requirements?: string[];
    max_contamination?: string;
    intended_application?: string;
  }>;
}

export function ExternalReuse() {
  const { profile } = useProfile();
  const [selectedId, setSelectedId] = useState(
    () => profile.waste_streams[0]?.id || "",
  );
  const [facilities, setFacilities] = useState<NetworkFacility[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");

  const loadDemands = () => {
    setStatus("loading");
    fetch("/api/network/demands")
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((d) => {
        setFacilities(Array.isArray(d) ? d : []);
        setStatus("ready");
      })
      .catch(() => setStatus("error"));
  };

  useEffect(() => {
    loadDemands();
  }, []);

  const activeWaste =
    profile.waste_streams.find((w) => w.id === selectedId) ||
    profile.waste_streams[0];
  const scope = classifyMaterialScope(activeWaste?.material);

  const candidates =
    activeWaste && scope.supported && scope.normalizedFamily
      ? facilities.flatMap((fac) =>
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

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        section="Intelligence"
        title="External reuse"
        description="Compare your selected waste stream against external receiver demands. Demonstration receivers are clearly labeled and require sample testing and authorization."
        actions={<StatusIndicator tone="demo">Public Demo Network Data</StatusIndicator>}
      />

      {profile.waste_streams.length === 0 ? (
        <WorkspaceEmpty
          title="No waste streams available"
          description="Record a waste stream in your profile to compare against external receiver demands."
          action={
            <Link to="/app/waste-streams" className="ws-btn ws-btn--primary">
              Record waste stream
            </Link>
          }
        />
      ) : (
        <>
          <div className="ws-panel space-y-3">
            <div className="ws-field max-w-xl">
              <label className="ws-field__label" htmlFor="er-select">
                Waste stream to match externally
              </label>
              <select
                id="er-select"
                value={activeWaste?.id || ""}
                onChange={(e) => setSelectedId(e.target.value)}
                className="p-2.5 text-sm font-medium"
              >
                {profile.waste_streams.map((w) => (
                  <option key={w.id} value={w.id}>
                    {w.name} ({w.material || "Unspecified"} · {w.quantity} kg/mo)
                  </option>
                ))}
              </select>
            </div>
            {!scope.supported && (
              <div className="p-3 rounded border border-warning/40 bg-warning-bg text-sm">
                {scope.reason}
              </div>
            )}
          </div>

          {status === "loading" && (
            <WorkspaceLoading message="Loading Firestore receiver demands..." />
          )}
          {status === "error" && (
            <WorkspaceError
              description="Could not reach /api/network/demands."
              onRetry={loadDemands}
            />
          )}
          {status === "ready" && scope.supported && candidates.length === 0 && (
            <WorkspaceEmpty
              title={`No receiver demands matched ${scope.normalizedFamily}`}
              description="None of the currently listed demonstration receivers match this polymer family."
            />
          )}
          {status === "ready" && candidates.length > 0 && (
            <div className="ws-table-wrap">
              <table className="ws-table">
                <thead>
                  <tr>
                    <th>Receiver (Demo)</th>
                    <th>Location</th>
                    <th>Material Demand</th>
                    <th>Volume Range</th>
                    <th>Volume Check</th>
                    <th>Processing &amp; Contamination</th>
                  </tr>
                </thead>
                <tbody>
                  {candidates.map(({ fac, demand, volumeFit }, idx) => (
                    <tr key={`${fac.facility_id}-${idx}`}>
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
                      <td>
                        <div className="font-semibold">{demand.material}</div>
                        <div className="text-xs text-secondary">
                          {demand.intended_application || "Application unspecified"}
                        </div>
                      </td>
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
                      <td className="text-xs text-secondary">
                        <div>
                          Forms: {demand.acceptable_forms?.join(", ") || "Unspecified"}
                        </div>
                        <div>
                          Max contamination: {demand.max_contamination || "Unspecified"}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}
