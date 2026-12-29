import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import {
  Action,
  PageHeader,
  PublicFooter,
  PublicNavigation,
} from "../components/Editorial";

const stages = [
  {
    stage: "Stage 01",
    title: "Profile your industry",
    summary:
      "Establish your facility baseline: company details, location, manufacturing sector, and primary production equipment.",
    inputs: "Industry type, active manufacturing processes, facility location",
    workspaceLink: "/app/profile",
    workspaceLabel: "Open industry profile",
  },
  {
    stage: "Stage 02",
    title: "Map products & raw materials",
    summary:
      "Document what enters and leaves your line—virgin polymer inputs, grade notes, and finished product requirements.",
    inputs: "Raw material polymers, product lines, process-to-material mapping",
    workspaceLink: "/app/materials",
    workspaceLabel: "Open raw materials",
  },
  {
    stage: "Stage 03",
    title: "Characterize waste streams",
    summary:
      "Log each post-industrial scrap lot with its polymer family, physical form (regrind, film, pellets, runners), monthly quantity, and contamination profile.",
    inputs: "Polymer family, source process, physical form, monthly volume, contamination",
    workspaceLink: "/app/waste",
    workspaceLabel: "Open waste streams",
  },
  {
    stage: "Stage 04",
    title: "Evaluate compatibility & evidence",
    summary:
      "Run mandatory compatibility checks against transformation pathways and receiver demands while inspecting linked scientific studies.",
    inputs: "Process compatibility rules, receiver demand tolerances, evidence records",
    workspaceLink: "/app/evidence",
    workspaceLabel: "Inspect scientific evidence",
  },
  {
    stage: "Stage 05",
    title: "Review opportunities & validate",
    summary:
      "Compare internal recovery options and external symbiosis candidates, reviewing missing-data flags and required lab/line validation before acting.",
    inputs: "Candidate pathways, limitations, engineering validation checklist",
    workspaceLink: "/app/opportunities",
    workspaceLabel: "Review opportunities",
  },
];

export function HowItWorks() {
  return (
    <div className="public">
      <PublicNavigation />
      <main id="main">
        <div className="spread" style={{ paddingTop: "3rem", paddingBottom: "1rem" }}>
          <PageHeader section="How it works" title="From waste stream to engineering assessment">
            SymbioLink guides manufacturing teams through five structured stages
            so every recovery decision is grounded in process context,
            compatibility constraints, and verifiable evidence.
          </PageHeader>
        </div>

        <section className="spread">
          <span className="kicker">Five-Stage Workflow</span>
          <h2>Step-by-step operational sequence</h2>
          <ol className="steps">
            {stages.map((s) => (
              <li key={s.stage}>
                {s.title}
                <p>{s.summary}</p>
              </li>
            ))}
          </ol>
        </section>

        <section className="forest spread">
          <span className="kicker">Stage Details</span>
          <h2>Inputs, outputs, and workspace tools</h2>
          <div className="papers">
            {stages.map((s) => (
              <article key={s.stage}>
                <small>{s.stage}</small>
                <h3>{s.title}</h3>
                <p>{s.summary}</p>
                <p style={{ fontSize: "0.84rem", marginTop: "0.6rem" }}>
                  <strong>Captured context:</strong> {s.inputs}
                </p>
                <div style={{ marginTop: "0.9rem" }}>
                  <Action to={s.workspaceLink} quiet>
                    {s.workspaceLabel}
                  </Action>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="spread introduction">
          <div>
            <span className="kicker">Decision Discipline</span>
            <h2>Why abstention and validation matter</h2>
          </div>
          <div>
            <p>
              Industrial polymer recovery fails when dissimilar grades, thermal
              degradation history, or unknown additives are treated as
              interchangeable. SymbioLink enforces mandatory checks before
              ranking and flags missing decisive evidence rather than inventing
              yields or environmental savings.
            </p>
            <p>
              Every candidate—whether internal regrind blending or an external
              industrial symbiosis transfer—must pass sample testing and
              process-engineering verification at the receiving line.
            </p>
            <Action to="/onboarding" quiet>
              Try the 7-step onboarding wizard
            </Action>
          </div>
        </section>

        <section className="closing">
          <h2>Ready to profile your facility?</h2>
          <Link to="/onboarding" className="action">
            Get started <ArrowRight size={16} />
          </Link>
        </section>
      </main>
      <PublicFooter />
    </div>
  );
}
