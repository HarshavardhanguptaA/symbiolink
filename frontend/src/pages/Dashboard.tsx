import { Link } from "react-router-dom";
import { useProfile } from "../context/ProfileContext";
import { Action, PageHeader } from "../components/Editorial";
export function Dashboard() {
  const { profile: p } = useProfile();
  const rows = [
    ["Products & processes", p.products.length, "products"],
    ["Raw materials", p.raw_materials.length, "materials"],
    ["Waste streams", p.waste_streams.length, "waste"],
    ["Material demands", p.material_demands.length, "demands"],
  ] as const;
  const complete = [
    Boolean(p.company_name && p.location && p.industry_sector),
    !!p.products.length,
    !!p.raw_materials.length,
    !!p.mappings.length,
    !!p.waste_streams.length,
    !!p.material_demands.length,
  ].filter(Boolean).length;
  return (
    <>
      <PageHeader
        section="Industry overview"
        title={p.company_name || "Your material workspace"}
      >
        {[p.industry_sector, p.location].filter(Boolean).join(" · ") ||
          "Create an industry profile to map your material streams."}
      </PageHeader>
      <div className="profile-summary">
        <span>
          Profile coverage <strong>{complete} / 6 sections</strong>
        </span>
        <Action to="/onboarding" quiet>
          {complete ? "Review profile" : "Create profile"}
        </Action>
      </div>
      <div className="metrics">
        {rows.map(([label, n, to]) => (
          <Link key={to} to={"/app/" + to}>
            <small>{label}</small>
            <b>{n}</b>
          </Link>
        ))}
      </div>
      <h2 className="display">Recovery opportunities</h2>
      <div className="twocol papers">
        <article>
          <h3>Internal recovery</h3>
          <p>
            {p.waste_streams.length} waste streams in your profile. Inspect a
            stream and its available pathway.
          </p>
          <Action quiet to="/app/opportunities?mode=internal">
            Review streams
          </Action>
        </article>
        <article>
          <h3>Industrial symbiosis</h3>
          <p>
            Inspect current receiver demands and preliminary material matches
            for your facility.
          </p>
          <Action quiet to="/app/opportunities?mode=external">
            Find potential receivers
          </Action>
        </article>
      </div>
      <div className="sectionline">
        <h2 className="display">Scientific evidence</h2>
        <Action quiet to="/app/evidence">
          Browse records
        </Action>
      </div>
      <p>
        Inspect the sources and limitations behind stored pathways before
        planning a trial.
      </p>
    </>
  );
}
