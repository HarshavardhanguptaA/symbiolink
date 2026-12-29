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
  AnimatedMarquee,
  ArchitecturalArtwork,
  CircularityArtwork,
  EditorialHero,
  FluidMaterialArtwork,
  ImageReveal,
  NetworkArtwork,
  ScrollReveal,
  SectionLabel,
} from "../components/MotionAndArtwork";

const workflowSteps = [
  {
    title: "Profile your industry",
    detail:
      "Record manufacturing sector, active processes, raw resin inputs, and finished product lines.",
  },
  {
    title: "Characterize waste streams",
    detail:
      "Capture each lot's polymer family, physical form, monthly volume, and contamination profile.",
  },
  {
    title: "Explore marketplace demand",
    detail:
      "Filter polymer families, industrial waste categories, and recorded receiver demands.",
  },
  {
    title: "Run compatibility checks",
    detail:
      "Apply mandatory polymer, volume, and evidence gates before ranking any pathway.",
  },
  {
    title: "Validate with engineering",
    detail:
      "Inspect grounded explanations, preserved unknowns, and sample testing requirements.",
  },
];

export function Landing() {
  return (
    <div className="public">
      <PublicNavigation surface="yellow" />
      <main id="main">
        {/* 1. Typography-led hero with fluid cobalt blue sculpture */}
        <EditorialHero
          label="Industrial Symbiosis Intelligence"
          lines={[
            { text: "RETHINK." },
            { text: "RECOVER.", accent: true },
            { text: "RECONNECT." },
          ]}
          subhead={
            <>
              One industry&apos;s waste.{" "}
              <AccentText>Another industry&apos;s resource.</AccentText>
            </>
          }
          description="SymbioLink helps plastic-manufacturing MSMEs evaluate whether post-industrial scrap can be recovered on their own production line or matched with an authorized external receiver—grounded in process compatibility and scientific evidence."
          actions={
            <>
              <EditorialCTA to="/platform" size="lg">
                Explore platform
              </EditorialCTA>
              <EditorialCTA to="/marketplace" size="lg" direction="right">
                Discover materials
              </EditorialCTA>
            </>
          }
          artwork={<FluidMaterialArtwork eager />}
        />

        {/* Kinetic Typography Marquee */}
        <AnimatedMarquee
          items={[
            { text: "RECOVER" },
            { text: "REUSE", accent: true },
            { text: "RECONNECT" },
            { text: "REPEAT", accent: true },
          ]}
        />

        {/* 2. Platform introduction with architectural sculpture */}
        <section className="spread editorial-split">
          <ScrollReveal>
            <SectionLabel>Industrial Collaboration</SectionLabel>
            <h2>
              Connected systems for{" "}
              <AccentText>post-industrial recovery</AccentText>
            </h2>
            <p style={{ maxWidth: "52ch" }}>
              Clean runners, sprues, film trimmings, and off-spec lots carry
              retained polymer value. SymbioLink connects facility process
              context, receiver tolerances, and scientific literature so MSMEs
              can evaluate realistic reuse routes before downcycling or
              disposal.
            </p>
            <div className="actions">
              <EditorialCTA to="/platform" size="md">
                Explore architecture
              </EditorialCTA>
            </div>
          </ScrollReveal>
          <ScrollReveal delayMs={120}>
            <ArchitecturalArtwork />
          </ScrollReveal>
        </section>

        {/* 3. Material marketplace preview (full-colour polymer photography) */}
        <section id="materials" className="spread">
          <ScrollReveal>
            <div className="sectionline">
              <div>
                <SectionLabel>Material Marketplace</SectionLabel>
                <h2>
                  Explore <AccentText>five polymer</AccentText> families
                </h2>
              </div>
              <Action to="/marketplace" quiet>
                Open marketplace
              </Action>
            </div>
          </ScrollReveal>
          <div className="gallery">
            {families.map((f, i) => (
              <ScrollReveal key={f[0]} delayMs={i * 70}>
                <MaterialCard family={f} />
              </ScrollReveal>
            ))}
          </div>
        </section>

        {/* 4. Natural industrial photography study */}
        <section className="spread editorial-split">
          <ImageReveal
            src="/materials/cover.webp"
            alt="Full-colour studio study of post-industrial polymer specimens and regrind"
            caption="Natural Material Study · Post-Industrial Polymers"
          />
          <ScrollReveal delayMs={100}>
            <SectionLabel>Authentic Material Context</SectionLabel>
            <h2>
              Lot-level precision.{" "}
              <AccentText outlined>No guesswork.</AccentText>
            </h2>
            <p style={{ maxWidth: "52ch" }}>
              Polymer recovery depends on real physical characteristics—resin
              family, physical form, thermal history, and contamination.
              SymbioLink keeps missing measurements visible rather than hiding
              gaps behind uncalibrated scores.
            </p>
            <div className="actions">
              <EditorialCTA to="/app/evidence" size="md">
                Inspect scientific evidence
              </EditorialCTA>
            </div>
          </ScrollReveal>
        </section>

        {/* 5. AI-powered matching overview with network sculpture */}
        <section id="ai-matching" className="spread editorial-split">
          <ScrollReveal>
            <SectionLabel>AI-Powered Matching</SectionLabel>
            <h2>
              Rules before ranking.{" "}
              <AccentText>Evidence before action.</AccentText>
            </h2>
            <p style={{ maxWidth: "52ch" }}>
              Deterministic polymer, volume, and evidence checks run before any
              candidate pathway is ordered. The interface is architected for
              future ML reranking and LLM explanation synthesis without
              fabricating scores or environmental claims.
            </p>
            <p style={{ fontSize: "0.84rem" }}>
              <em>
                Note: Sculptural network visuals represent conceptual
                architecture and are distinct from lot-specific compatibility
                outputs.
              </em>
            </p>
            <div className="actions">
              <EditorialCTA to="/ai-matching" size="md">
                Open AI Matching
              </EditorialCTA>
            </div>
          </ScrollReveal>
          <ScrollReveal delayMs={120}>
            <NetworkArtwork />
          </ScrollReveal>
        </section>

        {/* 6. How SymbioLink works */}
        <section id="method" className="spread">
          <ScrollReveal>
            <div className="sectionline">
              <div>
                <SectionLabel>How SymbioLink Works</SectionLabel>
                <h2>
                  Five stages from{" "}
                  <AccentText>scrap to assessment</AccentText>
                </h2>
              </div>
              <Action to="/platform#how-it-works" quiet>
                Detailed timeline
              </Action>
            </div>
          </ScrollReveal>
          <ol className="steps">
            {workflowSteps.map((s, i) => (
              <li key={s.title}>
                <ScrollReveal delayMs={i * 60}>
                  {s.title}
                  <p>{s.detail}</p>
                </ScrollReveal>
              </li>
            ))}
          </ol>
        </section>

        {/* 7. Circularity & Sustainability with circular sculpture */}
        <section className="spread editorial-split">
          <ScrollReveal>
            <CircularityArtwork />
          </ScrollReveal>
          <ScrollReveal delayMs={100}>
            <SectionLabel>Circular Manufacturing</SectionLabel>
            <h2>
              Closed-loop <AccentText>material retention</AccentText>
            </h2>
            <p style={{ maxWidth: "52ch" }}>
              Keeping post-industrial polymers at their highest functional grade
              reduces virgin resin demand and avoids premature downcycling.
              Every candidate pathway flags required laboratory and line testing
              before production deployment.
            </p>
            <div className="actions">
              <EditorialCTA to="/about" size="md">
                About SymbioLink
              </EditorialCTA>
            </div>
          </ScrollReveal>
        </section>

        {/* 8. Expressive Editorial Closing CTA */}
        <section className="closing">
          <AnimatedHeading
            as="h2"
            lines={[
              { text: "THE FUTURE" },
              { text: "IS CIRCULAR.", accent: true },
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
