import {
  Action,
  EditorialCTA,
  PublicFooter,
  PublicNavigation,
} from "../components/Editorial";
import {
  AccentText,
  AnimatedHeading,
  CircularityArtwork,
  EditorialHero,
  ImageReveal,
  ScrollReveal,
  SectionLabel,
  StickyPrinciples,
} from "../components/MotionAndArtwork";

const objectives = [
  {
    code: "01",
    title: "Structured MSME Waste Mapping",
    description:
      "Give small and medium manufacturers a practical way to record products, raw polymers, active processes, and post-industrial scrap lots.",
    artwork: "/artwork/11-connected-materials.webp",
    artworkAlt: "Interconnected modular industrial blocks",
  },
  {
    code: "02",
    title: "Constraint-First Compatibility",
    description:
      "Enforce polymer family, physical form, contamination, and evidence gates before ranking any recovery pathway.",
    artwork: "/artwork/08-recycled-polymer-ribbon.webp",
    artworkAlt: "Cobalt blue recycled polymer ribbon sculpture",
  },
  {
    code: "03",
    title: "Evidence-Grounded Decisions",
    description:
      "Link candidate internal and external routes to stored scientific literature and explicitly surface missing data.",
    artwork: "/artwork/09-industrial-network-globe.webp",
    artworkAlt: "Cobalt blue industrial network globe sculpture",
  },
  {
    code: "04",
    title: "Engineering Validation Discipline",
    description:
      "Ensure every software recommendation is treated as decision support requiring sample testing and engineering sign-off.",
    artwork: "/artwork/03-material-recovery-loop.webp",
    artworkAlt: "Closed-loop material recovery sculpture",
  },
];

export function About() {
  return (
    <div className="public">
      <PublicNavigation surface="yellow" />
      <main id="main">
        <EditorialHero
          label="About SymbioLink"
          lines={[
            { text: "EVIDENCE" },
            { text: "BEFORE", accent: true },
            { text: "ACTION." },
          ]}
          description="Built to help Micro, Small, and Medium Enterprises evaluate internal material recovery and authorized external reuse without sacrificing engineering rigor."
          artwork={<CircularityArtwork eager />}
        />

        <section className="spread editorial-split">
          <ImageReveal
            src="/materials/cover.webp"
            alt="Full-colour studio study of industrial polymer scrap and test specimens"
            caption="Post-Industrial Polymer Specimens"
          />
          <ScrollReveal delayMs={100}>
            <SectionLabel>Mission &amp; Vision</SectionLabel>
            <h2>
              Making industrial material intelligence{" "}
              <AccentText>practical</AccentText>
            </h2>
            <p>
              Our mission is to help MSMEs keep post-industrial polymer scrap in
              productive use—first by evaluating internal line recovery, and
              second by identifying compatible external receivers when internal
              reuse is not feasible.
            </p>
            <p>
              Our vision is a transparent industrial symbiosis ecosystem where
              every material transfer is backed by clear specifications,
              verifiable scientific evidence, and documented engineering
              validation.
            </p>
          </ScrollReveal>
        </section>

        <StickyPrinciples
          label="Project Objectives"
          title="Core design principles"
          items={objectives}
        />

        <section className="spread twocol">
          <ScrollReveal>
            <article>
              <SectionLabel>Industrial Sustainability</SectionLabel>
              <h3>Closing the loop at the factory floor</h3>
              <p>
                Post-industrial scrap from injection molding, extrusion, and
                film lines is often cleaner and more uniform than post-consumer
                waste. Capturing lot-level context early preserves resin
                integrity and reduces unnecessary virgin material consumption.
              </p>
              <div style={{ marginTop: "1rem" }}>
                <Action to="/marketplace" quiet>
                  Explore marketplace
                </Action>
              </div>
            </article>
          </ScrollReveal>
          <ScrollReveal delayMs={90}>
            <article>
              <SectionLabel>Circular Economy</SectionLabel>
              <h3>Prototype today, calibrated system tomorrow</h3>
              <p>
                The current prototype demonstrates the end-to-end workflow
                across five polymer families using local profile state,
                Firestore network demands, and stored evidence records. Future
                phases will add lot-level measurement validation, tenant
                isolation, and calibrated AI scoring.
              </p>
              <div style={{ marginTop: "1rem" }}>
                <Action to="/platform" quiet>
                  View platform overview
                </Action>
              </div>
            </article>
          </ScrollReveal>
        </section>

        <section className="closing">
          <AnimatedHeading
            as="h2"
            lines={[
              { text: "START YOUR" },
              { text: "ONBOARDING.", accent: true },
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
