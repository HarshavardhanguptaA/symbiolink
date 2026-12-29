import { ArrowRight, ArrowUpRight, Box, CheckCircle2, Factory, Layers, Recycle, Target } from "lucide-react";
import { Link } from "react-router-dom";
import { MetricCard } from "../components/workspace/WorkspaceUI";
import { useProfile } from "../context/ProfileContext";

const number = new Intl.NumberFormat();

export function Dashboard() {
  const { profile } = useProfile();
  const streams = profile.waste_streams;
  const monthlyWaste = streams.reduce((sum, stream) => sum + (Number(stream.quantity) || 0), 0);
  const sections = [
    { name: "Facility details", to: "/app/industry-profile", complete: Boolean(profile.company_name && profile.location && profile.industry_sector) },
    { name: "Products & processes", to: "/app/products", complete: profile.products.length > 0 },
    { name: "Raw materials", to: "/app/materials", complete: profile.raw_materials.length > 0 },
    { name: "Product–material mapping", to: "/onboarding", complete: profile.mappings.length > 0 },
    { name: "Waste streams", to: "/app/waste-streams", complete: streams.length > 0 },
    { name: "Material demands", to: "/app/material-demands", complete: profile.material_demands.length > 0 },
  ];
  const complete = sections.filter((section) => section.complete).length;
  const next = sections.find((section) => !section.complete);
  const facilityContext = [profile.industry_sector, profile.location].filter(Boolean).join(" · ");

  return (
    <div className="ws-dashboard">
      <header className="ws-dashboard-hero">
        <div className="ws-dashboard-hero__art" aria-hidden="true">
          <img src="/artwork/homepage-recycling-loop.webp" width={1254} height={1254} alt="" />
        </div>
        <div className="ws-dashboard-hero__content">
          <span className="ws-dashboard-hero__eyebrow">Facility overview</span>
          <h1>{profile.company_name || "Industry dashboard"}</h1>
          <p>{facilityContext || "Set up your facility and start tracking material recovery."}</p>
          <div className="ws-dashboard-hero__actions">
            <Link
              className="ws-btn ws-dashboard-hero__primary"
              to={streams.length ? "/app/ai-matching" : "/app/waste-streams"}
            >
              {streams.length ? "Analyse waste streams" : "Record waste stream"}
              <ArrowUpRight size={17} aria-hidden="true" />
            </Link>
            <Link className="ws-btn ws-dashboard-hero__secondary" to="/onboarding">
              {complete ? "Edit facility profile" : "Start onboarding"}
            </Link>
          </div>
        </div>
      </header>

      <section className="ws-dashboard-section" aria-labelledby="facility-snapshot">
        <h2 id="facility-snapshot">Facility snapshot</h2>
        <div className="ws-metric-grid">
          <MetricCard
            icon={<Recycle size={19} />}
            label="Waste streams"
            value={streams.length}
            sublabel={`${number.format(monthlyWaste)} kg/month recorded`}
            to="/app/waste-streams"
            accent
          />
          <MetricCard icon={<Box size={19} />} label="Products & processes" value={profile.products.length} to="/app/products" />
          <MetricCard icon={<Layers size={19} />} label="Raw materials" value={profile.raw_materials.length} to="/app/materials" />
          <MetricCard icon={<Target size={19} />} label="Material demands" value={profile.material_demands.length} to="/app/material-demands" />
        </div>
      </section>

      <div className="ws-dashboard-grid">
        <section className="ws-panel ws-dashboard-panel" aria-labelledby="recorded-streams">
          <header className="ws-dashboard-panel__head">
            <h2 id="recorded-streams">Recorded waste streams</h2>
            <Link to="/app/waste-streams" className="ws-dashboard-link">
              View all <ArrowRight size={15} aria-hidden="true" />
            </Link>
          </header>
          {streams.length ? (
            <ul className="ws-stream-list">
              {streams.slice(0, 4).map((stream) => (
                <li key={stream.id}>
                  <span className="ws-stream-list__material">{stream.material || "—"}</span>
                  <div className="ws-stream-list__details">
                    <strong>{stream.name || "Unnamed stream"}</strong>
                    {stream.source_process && <span>{stream.source_process}</span>}
                  </div>
                  <span className="ws-stream-list__quantity">{number.format(Number(stream.quantity) || 0)} <small>kg/mo</small></span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="ws-dashboard-note">Recorded streams will appear here with their source process and monthly volume.</p>
          )}
          <Link className="ws-dashboard-link ws-dashboard-panel__footer" to="/app/scientific-evidence/review">
            Review paper findings <ArrowUpRight size={15} aria-hidden="true" />
          </Link>
        </section>

        <section className="ws-panel ws-dashboard-panel" aria-labelledby="profile-progress">
          <header className="ws-dashboard-panel__head">
            <h2 id="profile-progress">Profile readiness</h2>
            <span className="ws-dashboard-progress__value">{complete} / {sections.length}</span>
          </header>
          <progress className="ws-dashboard-progress" value={complete} max={sections.length} aria-label="Completed profile sections" />
          <ul className="ws-readiness-list">
            {sections.map((section) => (
              <li key={section.name}>
                <Link to={section.to}>
                  {section.complete ? <CheckCircle2 size={16} aria-hidden="true" /> : <span className="ws-readiness-list__empty" aria-hidden="true" />}
                  <span>{section.name}</span>
                  <span className="sr-only">{section.complete ? "Complete" : "Incomplete"}</span>
                </Link>
              </li>
            ))}
          </ul>
          {next && <Link className="ws-dashboard-link ws-dashboard-panel__footer" to={next.to}>Complete {next.name.toLowerCase()} <ArrowRight size={15} aria-hidden="true" /></Link>}
        </section>
      </div>

      {(profile.company_size || profile.production_capacity > 0) && (
        <dl className="ws-panel ws-dashboard-facility">
          <div className="ws-dashboard-facility__icon"><Factory size={19} aria-hidden="true" /></div>
          {profile.company_size && <div><dt>Company size</dt><dd>{profile.company_size}</dd></div>}
          {profile.production_capacity > 0 && <div><dt>Monthly capacity</dt><dd>{number.format(profile.production_capacity)} {profile.production_unit}</dd></div>}
        </dl>
      )}
    </div>
  );
}
