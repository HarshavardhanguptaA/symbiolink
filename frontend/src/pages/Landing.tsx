import { Link } from "react-router-dom";
import { ArrowDown, ArrowRight } from "lucide-react";
import {
  Action,
  families,
  MaterialCard,
  PublicNavigation,
  Wordmark,
} from "../components/Editorial";
export function Landing() {
  return (
    <div className="public">
      <PublicNavigation />
      <main id="main">
        <section className="cover">
          <div className="cover-copy">
            <span className="kicker">
              <i /> Industrial material intelligence
            </span>
            <h1>
              Transform waste.
              <br />
              <em>Create value.</em>
            </h1>
            <p>
              Explore how manufacturing waste can become a resource for your own
              production line or another industry.
            </p>
            <div className="actions">
              <Action to="/app/opportunities">Explore opportunities</Action>
              <a className="textlink" href="#method">
                How it works <ArrowDown size={15} />
              </a>
            </div>
          </div>
          <figure className="cover-image">
            <img
              src="/materials/cover.webp"
              alt="Illustrative studio study of recovered plastic and manufacturing specimens"
            />
            <figcaption>
              Material study <span>Recycled polymers</span>
            </figcaption>
          </figure>
        </section>
        <section id="materials" className="spread">
          <div className="sectionline">
            <div>
              <span className="kicker">Material library</span>
              <h2>Explore the materials</h2>
            </div>
            <Action to="/app/library" quiet>
              View library
            </Action>
          </div>
          <div className="gallery">
            {families.map((f) => (
              <MaterialCard key={f[0]} family={f} />
            ))}
          </div>
        </section>
        <section id="platform" className="forest spread">
          <span className="kicker">Platform</span>
          <h2>Two routes to recovery</h2>
          <div className="twocol">
            <article>
              <h3>Internal recovery</h3>
              <p>
                Trace a waste stream back to the equipment, process and product
                that could use it within your facility.
              </p>
              <Action to="/app/opportunities?mode=internal" quiet>
                Review your streams
              </Action>
            </article>
            <article>
              <h3>Industrial symbiosis</h3>
              <p>
                Compare your available materials with receiver demands. Each
                potential exchange needs an engineering review.
              </p>
              <Action to="/app/opportunities?mode=external" quiet>
                Explore receiver demands
              </Action>
            </article>
          </div>
        </section>
        <section id="method" className="spread">
          <span className="kicker">How it works</span>
          <h2>From stream to assessment</h2>
          <ol className="steps">
            {[
              "Profile your industry",
              "Characterize waste streams",
              "Discover transformation pathways",
              "Evaluate compatibility",
              "Identify recovery opportunities",
            ].map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ol>
        </section>
        <section id="about" className="spread introduction">
          <div>
            <span className="kicker">Scientific intelligence</span>
            <h2>Evidence before implementation</h2>
          </div>
          <div>
            <p>
              SymbioLink brings process context, material records and published
              research into one workspace. Current results use stored evidence
              and heuristic matching. Grade-specific engineering constraints and
              reviewed dataset releases are planned.
            </p>
            <Action to="/app/evidence" quiet>
              Inspect the evidence
            </Action>
          </div>
        </section>
        <section className="closing">
          <h2>Map your material flows.</h2>
          <Link to="/onboarding" className="action">
            Get started <ArrowRight size={16} />
          </Link>
        </section>
      </main>
      <footer>
        <Wordmark />
        <span>Industrial material recovery</span>
        <Link to="/app">Workspace ↗</Link>
      </footer>
    </div>
  );
}
