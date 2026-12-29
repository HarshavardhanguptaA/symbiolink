import { useState, useEffect, useMemo } from "react";
import { Link } from "react-router-dom";
import { RefreshCw } from "lucide-react";
import { useProfile } from "../context/ProfileContext";
import {
  Action,
  EditorialCTA,
  families,
  MaterialCard,
  PageHeader,
  PublicFooter,
  PublicNavigation,
} from "../components/Editorial";
import {
  AccentText,
  AnimatedHeading,
  ScrollReveal,
  SectionLabel,
} from "../components/MotionAndArtwork";

export interface MarketplaceDemand {
  facility_id: string;
  company_name: string;
  industry_sector: string;
  city: string;
  state: string;
  demo_profile?: boolean;
  material_demands: Array<{
    id: string;
    material: string;
    required_quantity_min: number;
    required_quantity_max: number;
    unit: string;
    acceptable_forms?: string[];
    acceptable_processing_states?: string[];
    processing_requirements?: string[];
    max_contamination?: string;
    intended_application?: string;
  }>;
}

const wasteCategories = [
  {
    category: "Injection & Extrusion Scrap",
    forms: "Runners, sprues, purgings, off-spec parts",
    polymers: "PP, HDPE, PET, PVC",
    notes: "Typically single-polymer post-industrial lots when segregated at the press.",
  },
  {
    category: "Film & Sheet Trimmings",
    forms: "Edge trim, roll ends, die-cut skeletons",
    polymers: "LDPE, HDPE, PP",
    notes: "Requires moisture, ink, and laminate check before densification or extrusion.",
  },
  {
    category: "Regrind & Pellets",
    forms: "Granulated regrind, re-pelletized resin",
    polymers: "PP, HDPE, LDPE, PET",
    notes: "Requires melt-flow / thermal-history verification against receiver tolerances.",
  },
];

export function Marketplace() {
  const { profile, loadDemo } = useProfile();
  const [demands, setDemands] = useState<MarketplaceDemand[]>([]);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [searchQuery, setSearchQuery] = useState("");
  const [polymerFilter, setPolymerFilter] = useState("");
  const [listingFilter, setListingFilter] = useState<"all" | "supply" | "demand">("all");

  const loadDemands = () => {
    fetch("/api/network/demands")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to load marketplace demands");
        return res.json();
      })
      .then((data) => {
        if (!Array.isArray(data)) throw new Error("Invalid response format");
        setDemands(data);
        setStatus("ready");
      })
      .catch(() => setStatus("error"));
  };

  useEffect(() => {
    loadDemands();
  }, []);

  const filteredSupply = useMemo(() => {
    if (listingFilter === "demand") return [];
    return profile.waste_streams.filter((w) => {
      const q = searchQuery.toLowerCase();
      const matchesPolymer =
        !polymerFilter || w.material.toUpperCase().includes(polymerFilter);
      const matchesSearch =
        !q ||
        w.name.toLowerCase().includes(q) ||
        w.material.toLowerCase().includes(q) ||
        w.physical_form.toLowerCase().includes(q) ||
        w.source_process.toLowerCase().includes(q);
      return matchesPolymer && matchesSearch;
    });
  }, [profile.waste_streams, searchQuery, polymerFilter, listingFilter]);

  const filteredDemands = useMemo(() => {
    if (listingFilter === "supply") return [];
    const q = searchQuery.toLowerCase();
    const list: Array<{
      facility: MarketplaceDemand;
      demand: MarketplaceDemand["material_demands"][number];
    }> = [];
    demands.forEach((facility) => {
      facility.material_demands.forEach((demand) => {
        const matchesPolymer =
          !polymerFilter || demand.material.toUpperCase().includes(polymerFilter);
        const matchesSearch =
          !q ||
          demand.material.toLowerCase().includes(q) ||
          (facility.company_name || "").toLowerCase().includes(q) ||
          (facility.city || "").toLowerCase().includes(q) ||
          (demand.intended_application || "").toLowerCase().includes(q);
        if (matchesPolymer && matchesSearch) {
          list.push({ facility, demand });
        }
      });
    });
    return list;
  }, [demands, searchQuery, polymerFilter, listingFilter]);

  return (
    <div className="public">
      <PublicNavigation surface="yellow" />
      <main id="main">
        <div className="spread" style={{ paddingTop: "3rem", paddingBottom: "1rem" }}>
          <PageHeader
            section="Marketplace"
            title="Material discovery &amp; industrial listings"
          >
            Explore full-colour polymer specifications, industrial waste
            categories, your facility&apos;s recorded supply lots, and live
            receiver demands from the SymbioLink Firestore network.
          </PageHeader>
        </div>

        <section className="spread">
          <ScrollReveal>
            <div className="sectionline">
              <div>
                <SectionLabel>Polymer Families</SectionLabel>
                <h2>
                  Material specifications in{" "}
                  <AccentText>current scope</AccentText>
                </h2>
              </div>
              <Action to="/app/library" quiet>
                Workspace library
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

        <section className="spread">
          <ScrollReveal>
            <SectionLabel>Industrial Waste Categories</SectionLabel>
            <h2>
              Common <AccentText>post-industrial</AccentText> stream forms
            </h2>
          </ScrollReveal>
          <div className="papers">
            {wasteCategories.map((c, idx) => (
              <ScrollReveal key={c.category} delayMs={idx * 70}>
                <article>
                  <span className="editorial-num">0{idx + 1}</span>
                  <small>{c.polymers}</small>
                  <h3>{c.category}</h3>
                  <p>
                    <strong>Forms:</strong> {c.forms}
                  </p>
                  <p style={{ marginTop: "0.45rem" }}>{c.notes}</p>
                </article>
              </ScrollReveal>
            ))}
          </div>
        </section>

        <section className="spread">
          <div className="sectionline">
            <div>
              <SectionLabel>Supply &amp; Demand Exchange</SectionLabel>
              <h2>
                Active listings &amp;{" "}
                <AccentText>database integration</AccentText>
              </h2>
            </div>
            <div className="actions" style={{ marginTop: 0 }}>
              {profile.waste_streams.length === 0 && (
                <button
                  type="button"
                  className="textlink"
                  onClick={loadDemo}
                >
                  Load demo facility supply
                </button>
              )}
              <Action to="/ai-matching" quiet>
                Evaluate in AI Matching
              </Action>
            </div>
          </div>

          <div className="filters">
            <label>
              Search materials, processes, or cities
              <input
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="e.g. PP, HDPE, regrind, Pune"
              />
            </label>
            <label>
              Polymer family
              <select
                value={polymerFilter}
                onChange={(e) => setPolymerFilter(e.target.value)}
              >
                <option value="">All polymers</option>
                {families.map((f) => (
                  <option key={f[0]} value={f[0]}>
                    {f[0]} — {f[1]}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Listing side
              <select
                value={listingFilter}
                onChange={(e) =>
                  setListingFilter(e.target.value as "all" | "supply" | "demand")
                }
              >
                <option value="all">All (Supply &amp; Demand)</option>
                <option value="supply">Facility Supply (Your Waste)</option>
                <option value="demand">Network Demand (Receivers)</option>
              </select>
            </label>
          </div>

          {listingFilter !== "demand" && (
            <div style={{ marginBottom: "2.5rem" }}>
              <h3 className="display" style={{ fontSize: "1.8rem", marginBottom: "0.75rem" }}>
                Your facility supply ({filteredSupply.length})
              </h3>
              {filteredSupply.length > 0 ? (
                <div className="papers">
                  {filteredSupply.map((w) => (
                    <article key={w.id}>
                      <small>Facility Supply · {w.material}</small>
                      <h3>{w.name}</h3>
                      <p>
                        <strong>Volume:</strong> {w.quantity} kg/month ·{" "}
                        <strong>Form:</strong> {w.physical_form}
                      </p>
                      <p>
                        <strong>Source process:</strong> {w.source_process} ·{" "}
                        <strong>Contamination:</strong>{" "}
                        {w.contamination || "Unspecified"}
                      </p>
                      <div style={{ marginTop: "0.9rem" }}>
                        <Action to={`/ai-matching?waste_id=${w.id}`} quiet>
                          Match this lot
                        </Action>
                      </div>
                    </article>
                  ))}
                </div>
              ) : (
                <p>
                  No facility waste streams match your current filter.{" "}
                  <Link to="/onboarding" className="textlink" style={{ display: "inline" }}>
                    Add waste streams in onboarding
                  </Link>{" "}
                  or load the demo facility above.
                </p>
              )}
            </div>
          )}

          {listingFilter !== "supply" && (
            <div>
              <div className="sectionline" style={{ marginBottom: "0.75rem" }}>
                <h3 className="display" style={{ fontSize: "1.8rem" }}>
                  Network receiver demands ({filteredDemands.length})
                </h3>
                <button
                  type="button"
                  className="textlink"
                  onClick={() => {
                    setStatus("loading");
                    loadDemands();
                  }}
                  aria-label="Refresh demands from database"
                >
                  <RefreshCw size={14} /> Refresh
                </button>
              </div>

              {status === "loading" && (
                <p>Loading receiver demands from Firestore...</p>
              )}

              {status === "error" && (
                <div className="papers">
                  <article>
                    <small>Backend Connection</small>
                    <h3>Receiver demands unavailable</h3>
                    <p>
                      Could not reach <code>/api/network/demands</code>. Start the
                      FastAPI backend on port 8000 to load live Firestore receiver
                      listings.
                    </p>
                  </article>
                </div>
              )}

              {status === "ready" && filteredDemands.length === 0 && (
                <p>No network receiver demands match your current filters.</p>
              )}

              {status === "ready" && filteredDemands.length > 0 && (
                <div className="papers">
                  {filteredDemands.map(({ facility, demand }, idx) => (
                    <article key={`${facility.facility_id}-${demand.id || idx}`}>
                      <small>
                        Network Demand · {facility.city || "Location unspecified"}
                        {facility.state ? `, ${facility.state}` : ""} · Public Demo Data
                      </small>
                      <h3>{demand.material}</h3>
                      <p>
                        <strong>Receiver:</strong> {facility.company_name} (
                        {facility.industry_sector})
                      </p>
                      <p>
                        <strong>Required volume:</strong> {demand.required_quantity_min}–
                        {demand.required_quantity_max} {demand.unit}
                      </p>
                      <p>
                        <strong>Accepted forms:</strong>{" "}
                        {demand.acceptable_forms?.join(", ") || "Unspecified"} ·{" "}
                        <strong>Max contamination:</strong>{" "}
                        {demand.max_contamination || "Unspecified"}
                      </p>
                      <div style={{ marginTop: "0.9rem" }}>
                        <Action to="/ai-matching" quiet>
                          Evaluate compatibility
                        </Action>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>

        <section className="closing">
          <AnimatedHeading
            as="h2"
            lines={[
              { text: "EVALUATE" },
              { text: "COMPATIBILITY.", accent: true },
            ]}
          />
          <EditorialCTA to="/ai-matching" size="lg">
            Find AI matches
          </EditorialCTA>
        </section>
      </main>
      <PublicFooter />
    </div>
  );
}
