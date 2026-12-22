import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useProfile } from "../context/ProfileContext";
import {
  Action,
  families,
  MaterialCard,
  PageHeader,
} from "../components/Editorial";
export function Library() {
  const [params] = useSearchParams(),
    [q, setQ] = useState(""),
    [group, setGroup] = useState("");
  const { profile } = useProfile(),
    f = families.find((x) => x[0] === params.get("material"));
  if (f) {
    const streams = profile.waste_streams.filter(
      (w) => w.material.toUpperCase() === f[0],
    );
    return (
      <>
        <Action quiet to="/app/library">
          Material library
        </Action>
        <PageHeader section={f[2]} title={f[1]}>
          {f[0]}
        </PageHeader>
        <div className="introduction">
          <img
            className="detail-img"
            src={"/materials/" + f[0] + ".webp"}
            alt={"Illustrative " + f[1] + " texture"}
          />
          <div>
            <h2 className="display">Facility context</h2>
            {streams.length ? (
              streams.map((w) => (
                <article key={w.id}>
                  <b>{w.name}</b>
                  <p>
                    {w.source_process} · {w.physical_form}
                  </p>
                </article>
              ))
            ) : (
              <p>Your profile has no matching waste streams.</p>
            )}
            <h3>Properties and applications</h3>
            <p>
              Grade-specific measurements, qualified applications and reviewed
              pathways are unavailable in the current library.
            </p>
            <Action quiet to={"/app/evidence?material=" + f[0]}>
              Inspect evidence
            </Action>
          </div>
        </div>
      </>
    );
  }
  const list = families.filter(
    (f) =>
      (!group || f[2] === group) &&
      f.join(" ").toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <>
      <PageHeader section="Knowledge" title="Material library">
        Browse the five polymer families in the initial recovery scope.
      </PageHeader>
      <div className="filters">
        <label>
          Search materials
          <input value={q} onChange={(e) => setQ(e.target.value)} />
        </label>
        <label>
          Classification
          <select value={group} onChange={(e) => setGroup(e.target.value)}>
            <option value="">All classifications</option>
            {[...new Set(families.map((f) => f[2]))].map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="gallery library">
        {list.map((f) => (
          <MaterialCard family={f} key={f[0]} />
        ))}
      </div>
      {!list.length && <p>No materials match your filters.</p>}
    </>
  );
}
export function Demands() {
  const { profile } = useProfile();
  return (
    <>
      <PageHeader section="My industry" title="Material demands">
        Your facility’s recorded requirements for incoming material.
      </PageHeader>
      <Action to="/onboarding?step=6">Edit demands</Action>
      <div className="papers">
        {profile.material_demands.map((d) => (
          <article key={d.id}>
            <small>{d.intended_application}</small>
            <h3>{d.material}</h3>
            <p>
              {d.required_quantity_min}–{d.required_quantity_max} {d.unit}
            </p>
            <p>
              Accepted forms · {d.acceptable_forms.join(", ") || "Unspecified"}
            </p>
            <p>
              Processing ·{" "}
              {[
                ...d.acceptable_processing_states,
                ...d.processing_requirements,
              ].join(", ") || "Unspecified"}
            </p>
            <p>
              Maximum contamination · {d.max_contamination || "Unspecified"}
            </p>
          </article>
        ))}
      </div>
      {!profile.material_demands.length && <p>No material demands recorded.</p>}
    </>
  );
}
