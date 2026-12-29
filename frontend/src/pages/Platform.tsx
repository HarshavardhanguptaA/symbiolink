import {
  Action,
  EditorialCTA,
  families,
  MaterialCard,
  PublicFooter,
  PublicNavigation,
} from "../components/Editorial";
import {
  AccentText,
  AnimatedHeading,
  ArchitecturalArtwork,
  CircularityArtwork,
  EditorialHero,
  ProcessTimeline,
  ScrollReveal,
  SectionLabel,
} from "../components/MotionAndArtwork";

const problemsAddressed = [
  {
    num: "01",
    title: "Fragmented scrap characterization",
    body: "MSMEs generate clean post-industrial runners, sprues, film trim, and off-spec lots, yet lack structured ways to record polymer family, physical form, and contamination limits.",
  },
  {
    num: "02",
    title: "Unverified matching risks",
    body: "Generic directories pair buyers and sellers by keyword alone without checking process compatibility, moisture/contamination thresholds, or missing decisive data.",
  },
  {
    num: "03",
    title: "Disconnected scientific literature",
    body: "Published polymer reprocessing studies rarely connect directly to shop-floor equipment, blend ratios, or receiver specifications.",
  },
];

const workflowSteps = [
  {
    stage: "Stage 01",
    title: "Profile your industry",
    summary:
      "Record company details, facility location, manufacturing sector, and primary production processes.",
    to: "/app/profile",
    cta: "Industry profile",
  },
  {
    stage: "Stage 02",
    title: "Map materials & products",
    summary:
      "Capture virgin polymer inputs, product lines, and process-to-material mappings inside your plant.",
    to: "/app/materials",
    cta: "Raw materials",
  },
  {
    stage: "Stage 03",
    title: "Characterize waste streams",
    summary:
      "Log each scrap lot's polymer family, physical form, monthly volume, processing state, and contamination notes.",
    to: "/app/waste",
    cta: "Waste streams",
  },
  {
    stage: "Stage 04",
    title: "Discover marketplace demand",
    summary:
      "Filter polymer families, industrial waste categories, and recorded receiver demands across the network.",
    to: "/marketplace",
    cta: "Open marketplace",
  },
  {
    stage: "Stage 05",
    title: "Evaluate AI Matching & validate",
    summary:
      "Review compatibility checks, scientific evidence, and missing-data flags before conducting physical sample validation.",
    to: "/ai-matching",
    cta: "Open AI Matching",
  },
];

export function Platform() {
  return (
    <div className="public">
      <PublicNavigation surface="yellow" />
      <main id="main">
        <EditorialHero
          label="Platform Architecture"
          lines={[
            { text: "CIRCULAR" },
            { text: "RECOVERY", accent: true },
            { text: "PLATFORM." },
          ]}
          description="SymbioLink is an industrial symbiosis decision-support platform for manufacturing MSMEs—connecting facility process context, mandatory compatibility gates, and scientific evidence in one auditable workspace."
          actions={
            <>
              <EditorialCTA to="/onboarding" size="lg" direction="right">
                Get started
              </EditorialCTA>
              <EditorialCTA to="/marketplace" size="lg">
                Browse marketplace
              </EditorialCTA>
            </>
          }
          artwork={<ArchitecturalArtwork eager />}
        />

        {/* Problems Addressed */}
        <section className="spread">
          <ScrollReveal>
            <SectionLabel>Problems Addressed</SectionLabel>
            <h2>
              Why industrial scrap recovery needs{" "}
              <AccentText>engineering structure</AccentText>
            </h2>
          </ScrollReveal>
          <div className="papers">
            {problemsAddressed.map((item) => (
              <ScrollReveal key={item.num}>
                <article>
                  <span className="editorial-num">{item.num}</span>
                  <h3>{item.title}</h3>
                  <p>{item.body}</p>
                </article>
              </ScrollReveal>
            ))}
          </div>
        </section>

        {/* Two Routes. One Circular Future. */}
        <section className="spread">
          <ScrollReveal>
            <SectionLabel>Industrial Symbiosis</SectionLabel>
            <h2>
              Two routes. <AccentText>One circular future.</AccentText>
            </h2>
          </ScrollReveal>
          <div className="editorial-split" style={{ marginTop: "2rem" }}>
            <ScrollReveal>
              <CircularityArtwork />
            </ScrollReveal>
            <ScrollReveal delayMs={100}>
              <span className="editorial-num">01</span>
              <h3 className="display" style={{ fontSize: "2.4rem" }}>
                Internal recovery
              </h3>
              <p>
                Traces a facility&apos;s own post-industrial scrap back to the
                equipment, process, and product line that could re-incorporate
                it—retaining material custody and reducing virgin resin spend.
                Requires blend-ratio and thermal-history verification before
                production runs.
              </p>
              <div className="actions">
                <EditorialCTA to="/app/opportunities?mode=internal" size="md">
                  Review internal recovery
                </EditorialCTA>
              </div>
            </ScrollReveal>
          </div>

          <div
            className="editorial-split"
            style={{
              marginTop: "3.5rem",
              paddingTop: "3rem",
              borderTop: "1px solid var(--border)",
            }}
          >
            <ScrollReveal>
              <span className="editorial-num">02</span>
              <h3 className="display" style={{ fontSize: "2.4rem" }}>
                Authorized external reuse
              </h3>
              <p>
                Compares available waste lots against recorded receiver
                demands—checking polymer family, physical form, monthly volume,
                and contamination tolerances. Every external match requires
                physical sample testing and receiver-side engineering approval.
              </p>
              <div className="actions">
                <EditorialCTA to="/marketplace" size="md">
                  Explore external demands
                </EditorialCTA>
              </div>
            </ScrollReveal>
            <ScrollReveal delayMs={100}>
              <ArchitecturalArtwork />
            </ScrollReveal>
          </div>
        </section>

        {/* How It Works — Editorial Process Timeline */}
        <section id="how-it-works" className="spread">
          <ScrollReveal>
            <SectionLabel>How It Works</SectionLabel>
            <h2>
              Five-stage <AccentText>operational workflow</AccentText>
            </h2>
          </ScrollReveal>
          <ProcessTimeline stages={workflowSteps} />
        </section>

        {/* Polymer Scope */}
        <section className="spread">
          <ScrollReveal>
            <div className="sectionline">
              <div>
                <SectionLabel>Polymer Scope</SectionLabel>
                <h2>
                  Initial <AccentText>material families</AccentText>
                </h2>
              </div>
              <Action to="/marketplace" quiet>
                Open marketplace
              </Action>
            </div>
          </ScrollReveal>
          <div className="gallery">
            {families.map((f, i) => (
              <ScrollReveal key={f[0]} delayMs={i * 60}>
                <MaterialCard family={f} />
              </ScrollReveal>
            ))}
          </div>
        </section>

        <section className="closing">
          <AnimatedHeading
            as="h2"
            lines={[
              { text: "MAP YOUR" },
              { text: "MATERIAL FLOWS.", accent: true },
            ]}
          />
          <EditorialCTA to="/onboarding" size="lg" direction="right">
            Get started
          </EditorialCTA>
        </section>
      </main>
      <PublicFooter />
    </div>
  );
}
