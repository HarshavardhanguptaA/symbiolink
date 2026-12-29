import { Link } from "react-router-dom";
import { useProfile } from "../context/ProfileContext";
import { classifyMaterialScope } from "../utils/materialScope";
import {
  MetricCard,
  StatusIndicator,
  WorkspacePageHeader,
} from "../components/workspace/WorkspaceUI";

export function Dashboard() {
  const { profile } = useProfile();

  const totalWasteKg = profile.waste_streams.reduce(
    (sum, w) => sum + (Number(w.quantity) || 0),
    0,
  );
  const supportedStreams = profile.waste_streams.filter(
    (w) => classifyMaterialScope(w.material).supported,
  ).length;
  const unsupportedStreams = profile.waste_streams.length - supportedStreams;

  const completedSections = [
    Boolean(profile.company_name && profile.location && profile.industry_sector),
    profile.products.length > 0,
    profile.raw_materials.length > 0,
    profile.mappings.length > 0,
    profile.waste_streams.length > 0,
    profile.material_demands.length > 0,
  ].filter(Boolean).length;

  const isDemo = profile.company_name === "Kovai Polymer Systems";

  const missingNotices: Array<{ label: string; to: string }> = [];
  if (!profile.company_name || !profile.industry_sector) {
    missingNotices.push({
      label: "Complete facility name and industry sector",
      to: "/app/industry-profile",
    });
  }
  if (profile.waste_streams.length === 0) {
    missingNotices.push({
      label: "Record at least one waste stream for compatibility analysis",
      to: "/app/waste-streams",
    });
  }
  if (profile.products.length === 0) {
    missingNotices.push({
      label: "Add products and manufacturing processes",
      to: "/app/products",
    });
  }
  if (profile.material_demands.length === 0) {
    missingNotices.push({
      label: "Document incoming material demands (optional)",
      to: "/app/material-demands",
    });
  }

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        section="Overview"
        title={profile.company_name || "Industry Dashboard"}
        description={
          [profile.industry_sector, profile.location]
            .filter(Boolean)
            .join(" · ") ||
          "Complete onboarding or update your industry profile to begin evaluating material recovery."
        }
        actions={
          <>
            {isDemo && <StatusIndicator tone="demo">Demo Profile</StatusIndicator>}
            <Link to="/app/ai-matching" className="ws-btn ws-btn--primary">
              Analyse recovery opportunities
            </Link>
            <Link to="/onboarding" className="ws-btn ws-btn--secondary">
              {completedSections > 0 ? "Edit in onboarding" : "Start onboarding"}
            </Link>
          </>
        }
      />

      {/* Real Facility Metrics */}
      <div className="ws-metric-grid">
        <MetricCard
          label="Products & processes"
          value={profile.products.length}
          sublabel="Registered facility products"
          to="/app/products"
        />
        <MetricCard
          label="Raw materials"
          value={profile.raw_materials.length}
          sublabel="Inventory records"
          to="/app/materials"
        />
        <MetricCard
          label="Waste streams"
          value={profile.waste_streams.length}
          sublabel={`${totalWasteKg} kg/month recorded`}
          to="/app/waste-streams"
          accent
        />
        <MetricCard
          label="Material demands"
          value={profile.material_demands.length}
          sublabel="Incoming feedstock specs"
          to="/app/material-demands"
        />
        <MetricCard
          label="Profile coverage"
          value={`${completedSections} / 6`}
          sublabel="Onboarding sections"
          to="/onboarding"
        />
      </div>

      {/* Quick Actions */}
      <section className="ws-panel space-y-3">
        <h2 className="text-base font-bold">Quick Actions</h2>
        <div className="flex flex-wrap gap-2.5">
          <Link to="/app/products" className="ws-btn ws-btn--secondary">
            + Add product
          </Link>
          <Link to="/app/materials" className="ws-btn ws-btn--secondary">
            + Add raw material
          </Link>
          <Link to="/app/waste-streams" className="ws-btn ws-btn--secondary">
            + Record waste stream
          </Link>
          <Link to="/app/material-demands" className="ws-btn ws-btn--secondary">
            + Add material demand
          </Link>
          <Link to="/app/marketplace" className="ws-btn ws-btn--secondary">
            Browse marketplace
          </Link>
        </div>
      </section>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Facility Summary */}
        <section className="ws-panel space-y-3">
          <span className="ws-kicker">Facility Summary</span>
          <h2 className="text-base font-bold">Operational Baseline</h2>
          <dl className="grid grid-cols-2 gap-y-3 gap-x-4 text-sm">
            <div>
              <dt className="ws-field__label">Company Size</dt>
              <dd className="font-medium mt-0.5">
                {profile.company_size || "Unspecified"}
              </dd>
            </div>
            <div>
              <dt className="ws-field__label">Monthly Capacity</dt>
              <dd className="font-medium mt-0.5">
                {profile.production_capacity > 0
                  ? `${profile.production_capacity} ${profile.production_unit}`
                  : "Unspecified"}
              </dd>
            </div>
            <div>
              <dt className="ws-field__label">Supported Polymer Lots</dt>
              <dd className="font-medium mt-0.5">
                {supportedStreams} of {profile.waste_streams.length}
              </dd>
            </div>
            <div>
              <dt className="ws-field__label">Outside Pilot Scope</dt>
              <dd className="font-medium mt-0.5">{unsupportedStreams}</dd>
            </div>
          </dl>
        </section>

        {/* Actionable Missing-Data Notices */}
        <section className="ws-panel space-y-3">
          <span className="ws-kicker">Data Readiness</span>
          <h2 className="text-base font-bold">Missing-Information Notices</h2>
          {missingNotices.length === 0 ? (
            <p className="text-sm text-secondary">
              Core profile sections are populated. Proceed to{" "}
              <Link to="/app/ai-matching" className="text-brand font-semibold hover:underline">
                AI Matching
              </Link>{" "}
              to evaluate individual waste streams.
            </p>
          ) : (
            <ul className="space-y-2 text-sm">
              {missingNotices.map((n) => (
                <li
                  key={n.label}
                  className="flex items-center justify-between gap-2 p-2.5 rounded border border-border bg-background"
                >
                  <span>{n.label}</span>
                  <Link
                    to={n.to}
                    className="text-brand font-semibold text-xs shrink-0 hover:underline"
                  >
                    Complete →
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
