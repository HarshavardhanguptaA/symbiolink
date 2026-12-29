import { useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { useProfile } from "../context/ProfileContext";
import { analyzeWaste } from "../services/api";
import type { MarketplaceDemand } from "./Marketplace";
import {
  Action,
  EditorialCTA,
  PublicFooter,
  PublicNavigation,
} from "../components/Editorial";
import {
  AccentText,
  AnimatedHeading,
  EditorialHero,
  NetworkArtwork,
  ScrollReveal,
  SectionLabel,
} from "../components/MotionAndArtwork";

interface RecommendationCandidate {
  pathway_name?: string;
  target_application?: string;
  compatibility_status?: string;
  explanation?: string;
  evidence_ids?: string[];
  limitations?: string[];
}

export function AiMatching() {
  const { profile, loadDemo } = useProfile();
  const [params] = useSearchParams();
  const initialWasteId = params.get("waste_id") || "";

  const [selectedWasteId, setSelectedWasteId] = useState(initialWasteId);
  const [demands, setDemands] = useState<MarketplaceDemand[]>([]);
  const [demandsStatus, setDemandsStatus] = useState<"loading" | "ready" | "error">("loading");

  const [apiStatus, setApiStatus] = useState<"idle" | "loading" | "ready" | "error">("idle");
  const [apiError, setApiError] = useState("");
  const [apiResults, setApiResults] = useState<RecommendationCandidate[]>([]);

  useEffect(() => {
    fetch("/api/network/demands")
      .then((res) => {
        if (!res.ok) throw new Error();
        return res.json();
      })
      .then((data) => {
        if (!Array.isArray(data)) throw new Error();
        setDemands(data);
        setDemandsStatus("ready");
      })
      .catch(() => setDemandsStatus("error"));
  }, []);

  const activeWaste =
    profile.waste_streams.find((w) => w.id === selectedWasteId) ||
    profile.waste_streams[0];

  const runCompatibilityCheck = async () => {
    if (!activeWaste) return;
    setApiStatus("loading");
    setApiError("");
    try {
      const response = await analyzeWaste({
        industry: profile.industry_sector || "Plastic Manufacturing",
        process: activeWaste.source_process || "Injection Molding",
        material: activeWaste.material,
        waste_type: activeWaste.physical_form || activeWaste.name,
        quantity_kg_month: Number(activeWaste.quantity) || 0,
        location: profile.location || "Unspecified",
      });
      const list = Array.isArray(response?.recommendations)
        ? response.recommendations
        : [];
      setApiResults(list);
      setApiStatus("ready");
    } catch {
      setApiStatus("error");
      setApiError(
        "Could not reach /api/recommend. Ensure the FastAPI backend is running on port 8000.",
      );
    }
  };

  const matchingReceivers = activeWaste
    ? demands.flatMap((facility) =>
        facility.material_demands
          .filter((d) => {
            const wMat = activeWaste.material.toLowerCase();
            const dMat = d.material.toLowerCase();
            return wMat === dMat || dMat.includes(wMat) || wMat.includes(dMat);
          })
          .map((demand) => {
            const qty = Number(activeWaste.quantity) || 0;
            const volumeGate =
              qty >= demand.required_quantity_min &&
              qty <= demand.required_quantity_max
                ? "Within requested volume band"
                : qty > demand.required_quantity_max
                  ? "Exceeds receiver maximum volume"
                  : "Below receiver minimum volume";
            return { facility, demand, volumeGate };
          }),
      )
    : [];

  return (
    <div className="public">
      <PublicNavigation surface="yellow" />
      <main id="main">
        <EditorialHero
          label="AI Matching"
          lines={[
            { text: "INTELLIGENT" },
            { text: "COMPATIBILITY.", accent: true },
          ]}
          maxPx={116}
          description="Evaluate industry matching, material compatibility, transformation alternatives, and evidence-grounded explanations—prepared for future ML reranking and LLM synthesis without fabricating scores or environmental metrics."
          note={
            <em>
              Conceptual sculpture illustrates network architecture; all
              compatibility checks below use deterministic rules and live API
              queries.
            </em>
          }
          artwork={<NetworkArtwork eager />}
        />

        <section className="spread">
          <div className="sectionline">
            <div>
              <SectionLabel>Lot Selection</SectionLabel>
              <h2>
                Select a <AccentText>waste stream</AccentText> to evaluate
              </h2>
            </div>
            {profile.waste_streams.length === 0 && (
              <EditorialCTA onClick={loadDemo} size="sm" direction="right">
                Load demo facility
              </EditorialCTA>
            )}
          </div>

          {profile.waste_streams.length > 0 && activeWaste ? (
            <>
              <div className="filters">
                <label>
                  Waste stream lot
                  <select
                    value={activeWaste.id}
                    onChange={(e) => {
                      setSelectedWasteId(e.target.value);
                      setApiStatus("idle");
                      setApiResults([]);
                    }}
                  >
                    {profile.waste_streams.map((w) => (
                      <option key={w.id} value={w.id}>
                        {w.name} ({w.material} · {w.quantity} kg/mo)
                      </option>
                    ))}
                  </select>
                </label>
                <div style={{ display: "flex", alignItems: "flex-end" }}>
                  <EditorialCTA
                    onClick={runCompatibilityCheck}
                    disabled={apiStatus === "loading"}
                    direction="right"
                  >
                    {apiStatus === "loading"
                      ? "Evaluating..."
                      : "Run backend pathway check"}
                  </EditorialCTA>
                </div>
              </div>

              <div className="papers">
                <article>
                  <small>Active Lot Context</small>
                  <h3>{activeWaste.name}</h3>
                  <p>
                    <strong>Polymer:</strong> {activeWaste.material} ·{" "}
                    <strong>Form:</strong> {activeWaste.physical_form} ·{" "}
                    <strong>Volume:</strong> {activeWaste.quantity} kg/month
                  </p>
                  <p>
                    <strong>Source process:</strong> {activeWaste.source_process} ·{" "}
                    <strong>Contamination:</strong>{" "}
                    {activeWaste.contamination || "Unknown (requires inspection)"}
                  </p>
                </article>
              </div>
            </>
          ) : (
            <div className="papers">
              <article>
                <small>No Facility Data</small>
                <h3>Add a waste stream to begin matching</h3>
                <p>
                  Complete onboarding or load the demonstration facility profile
                  to evaluate internal alternatives and external receiver matches.
                </p>
                <div style={{ marginTop: "0.9rem" }}>
                  <Action to="/onboarding" quiet>
                    Go to onboarding
                  </Action>
                </div>
              </article>
            </div>
          )}
        </section>

        <section className="spread">
          <ScrollReveal>
            <SectionLabel>Supply &amp; Demand Matching</SectionLabel>
            <h2>
              Compatible <AccentText>network receivers</AccentText>
            </h2>
          </ScrollReveal>
          {demandsStatus === "loading" && (
            <p>Checking live Firestore receiver demands...</p>
          )}
          {demandsStatus === "error" && (
            <div className="papers">
              <article>
                <small>Network Unavailable</small>
                <h3>Cannot reach receiver database</h3>
                <p>
                  Start the FastAPI backend on port 8000 to match against live
                  Firestore receiver demands.
                </p>
              </article>
            </div>
          )}
          {demandsStatus === "ready" && activeWaste && matchingReceivers.length === 0 && (
            <div className="papers">
              <article>
                <small>No Direct Overlap</small>
                <h3>No matching receiver demands found for {activeWaste.material}</h3>
                <p>
                  SymbioLink abstains from suggesting unverified partners when
                  polymer family alignment is absent.
                </p>
              </article>
            </div>
          )}
          {demandsStatus === "ready" && matchingReceivers.length > 0 && (
            <div className="papers">
              {matchingReceivers.map(({ facility, demand, volumeGate }, i) => (
                <article key={`${facility.facility_id}-${i}`}>
                  <span className="editorial-num">
                    {String(i + 1).padStart(2, "0")}
                  </span>
                  <small>
                    Public Demo Receiver · {facility.city}
                    {facility.state ? `, ${facility.state}` : ""}
                  </small>
                  <h3>{facility.company_name}</h3>
                  <p>
                    <strong>Requested material:</strong> {demand.material} ·{" "}
                    <strong>Volume check:</strong> {volumeGate}
                  </p>
                  <p>
                    <strong>Accepted forms:</strong>{" "}
                    {demand.acceptable_forms?.join(", ") || "Unspecified"} ·{" "}
                    <strong>Max contamination:</strong>{" "}
                    {demand.max_contamination || "Unspecified"}
                  </p>
                  <div style={{ marginTop: "0.9rem" }}>
                    <Action
                      to={`/app/recommendation?waste_id=${activeWaste.id}&demand_id=${demand.id}`}
                      quiet
                    >
                      View details
                    </Action>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>

        <section className="spread">
          <SectionLabel>Recommended Material Alternatives</SectionLabel>
          <h2>
            Backend <AccentText>pathway evaluation</AccentText>
          </h2>
          {apiStatus === "idle" && (
            <p>
              Click <strong>Run backend pathway check</strong> above to query{" "}
              <code>/api/recommend</code> for transformation alternatives and
              linked scientific evidence.
            </p>
          )}
          {apiStatus === "error" && (
            <div className="papers">
              <article>
                <small>API Error</small>
                <h3>Pathway service unreachable</h3>
                <p>{apiError}</p>
              </article>
            </div>
          )}
          {apiStatus === "ready" && apiResults.length === 0 && (
            <div className="papers">
              <article>
                <small>Abstention / Empty Result</small>
                <h3>No verified pathway returned</h3>
                <p>
                  The recommendation service returned no pathways for this
                  stream. Missing process or contamination evidence prevents
                  automatic ranking.
                </p>
              </article>
            </div>
          )}
          {apiStatus === "ready" && apiResults.length > 0 && (
            <div className="papers">
              {apiResults.map((rec, idx) => (
                <article key={idx}>
                  <span className="editorial-num">
                    {String(idx + 1).padStart(2, "0")}
                  </span>
                  <small>
                    Prototype Pathway Output · {rec.compatibility_status || "Review required"}
                  </small>
                  <h3>{rec.pathway_name || rec.target_application || "Candidate Pathway"}</h3>
                  <p>{rec.explanation || "Requires process-engineering review."}</p>
                  {rec.evidence_ids && rec.evidence_ids.length > 0 && (
                    <p style={{ marginTop: "0.5rem", fontSize: "0.84rem" }}>
                      <strong>Linked evidence IDs:</strong> {rec.evidence_ids.join(", ")}
                    </p>
                  )}
                </article>
              ))}
            </div>
          )}
        </section>

        <section className="spread introduction">
          <div>
            <SectionLabel>Environmental Impact &amp; AI Readiness</SectionLabel>
            <h2>
              No invented scores or{" "}
              <AccentText>unverified claims</AccentText>
            </h2>
          </div>
          <div>
            <p>
              SymbioLink is architected for future ML retrieval, reranking, and
              LLM-assisted explanation synthesis, but this interface does not
              fabricate compatibility percentages, model accuracy, or CO₂e
              savings.
            </p>
            <p>
              Environmental benefits depend on actual virgin-resin displacement,
              reprocessing energy, and transport distance—all of which require
              lot-level engineering and material validation before deployment.
            </p>
            <Action to="/app/evidence" quiet>
              Inspect scientific evidence base
            </Action>
          </div>
        </section>

        <section className="closing">
          <AnimatedHeading
            as="h2"
            lines={[
              { text: "CONTINUE TO" },
              { text: "YOUR WORKSPACE.", accent: true },
            ]}
          />
          <EditorialCTA to="/app" size="lg">
            Open dashboard
          </EditorialCTA>
        </section>
      </main>
      <PublicFooter />
    </div>
  );
}
