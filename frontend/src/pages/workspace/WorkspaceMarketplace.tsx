import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { useProfile } from "../../context/ProfileContext";
import { SUPPORTED_POLYMERS } from "../../utils/materialScope";
import {
  SecondaryButton,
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
    max_contamination?: string;
    intended_application?: string;
  }>;
}

export function WorkspaceMarketplace() {
  const { profile } = useProfile();
  const [demands, setDemands] = useState<NetworkFacility[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [query, setQuery] = useState("");
  const [polymer, setPolymer] = useState("");

  const fetchDemands = () => {
    setStatus("loading");
    fetch("/api/network/demands")
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((d) => {
        setDemands(Array.isArray(d) ? d : []);
        setStatus("ready");
      })
      .catch(() => setStatus("error"));
  };

  useEffect(() => {
    fetchDemands();
  }, []);

  const flatDemands = useMemo(() => {
    const q = query.toLowerCase();
    return demands.flatMap((fac) =>
      (fac.material_demands || [])
        .filter((d) => {
          const pMatch =
            !polymer || d.material.toUpperCase().includes(polymer);
          const qMatch =
            !q ||
            d.material.toLowerCase().includes(q) ||
            (fac.company_name || "").toLowerCase().includes(q) ||
            (fac.city || "").toLowerCase().includes(q);
          return pMatch && qMatch;
        })
        .map((demand) => ({ fac, demand })),
    );
  }, [demands, query, polymer]);

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        section="Knowledge"
        title="Marketplace"
        description="Operational supply and demand directory combining your facility's recorded waste streams with external receiver demands."
        actions={
          <Link to="/app/ai-matching" className="ws-btn ws-btn--primary">
            Open AI Matching
          </Link>
        }
      />

      <div className="ws-panel grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
        <div className="md:col-span-2 ws-field">
          <label className="ws-field__label" htmlFor="mkt-q">
            Search material, company, or city
          </label>
          <input
            id="mkt-q"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. HDPE, PP, Coimbatore"
            className="p-2 text-sm"
          />
        </div>
        <div className="ws-field">
          <label className="ws-field__label" htmlFor="mkt-poly">
            Polymer filter
          </label>
          <select
            id="mkt-poly"
            value={polymer}
            onChange={(e) => setPolymer(e.target.value)}
            className="p-2 text-sm"
          >
            <option value="">All polymers</option>
            {SUPPORTED_POLYMERS.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Facility Supply */}
      <section className="space-y-3">
        <h2 className="text-base font-bold">
          Your Facility Supply ({profile.waste_streams.length})
        </h2>
        {profile.waste_streams.length === 0 ? (
          <WorkspaceEmpty
            title="No facility supply lots"
            description="Record waste streams to list them alongside network receiver demands."
          />
        ) : (
          <div className="ws-table-wrap">
            <table className="ws-table">
              <thead>
                <tr>
                  <th>Waste Stream</th>
                  <th>Material</th>
                  <th>Quantity</th>
                  <th>Form</th>
                  <th className="text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {profile.waste_streams.map((w) => (
                  <tr key={w.id}>
                    <td className="font-semibold">{w.name}</td>
                    <td>{w.material || "Unspecified"}</td>
                    <td>{w.quantity} kg/month</td>
                    <td>{w.physical_form}</td>
                    <td className="text-right">
                      <Link
                        to={`/app/ai-matching?waste_id=${w.id}`}
                        className="text-brand font-semibold text-xs hover:underline"
                      >
                        Analyse in AI Matching →
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Network Demand */}
      <section className="space-y-3">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold">
              Network Receiver Demands ({flatDemands.length})
            </h2>
            <StatusIndicator tone="demo">Public Demo Data</StatusIndicator>
          </div>
          <SecondaryButton onClick={fetchDemands}>Refresh</SecondaryButton>
        </div>

        {status === "loading" && (
          <WorkspaceLoading message="Loading network demands..." />
        )}
        {status === "error" && (
          <WorkspaceError
            description="Could not reach /api/network/demands."
            onRetry={fetchDemands}
          />
        )}
        {status === "ready" && flatDemands.length === 0 && (
          <WorkspaceEmpty
            title="No matching receiver demands"
            description="Try clearing your search or polymer filter."
          />
        )}
        {status === "ready" && flatDemands.length > 0 && (
          <div className="ws-table-wrap">
            <table className="ws-table">
              <thead>
                <tr>
                  <th>Receiver</th>
                  <th>City</th>
                  <th>Material Required</th>
                  <th>Volume Range</th>
                  <th>Max Contamination</th>
                </tr>
              </thead>
              <tbody>
                {flatDemands.map(({ fac, demand }, idx) => (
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
                    <td className="font-semibold">{demand.material}</td>
                    <td>
                      {demand.required_quantity_min}–
                      {demand.required_quantity_max} {demand.unit}
                    </td>
                    <td>{demand.max_contamination || "Unspecified"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
