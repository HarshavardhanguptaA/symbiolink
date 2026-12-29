import { useEffect, useState } from "react";
import {
  WorkspaceEmpty,
  WorkspaceError,
  WorkspaceLoading,
  WorkspacePageHeader,
} from "../../components/workspace/WorkspaceUI";

const metricLabels = {
  plastic_waste_reused: "Plastic waste reused",
  plastic_waste_recycled: "Plastic waste recycled",
  injection_molding_scrap_generated: "Injection molding scrap generated",
  regranulate_used: "Regranulate used",
};

type Observation = {
  observation_id: string;
  manufacturer: string;
  city: string;
  country_code: string;
  metric: keyof typeof metricLabels;
  reporting_year: number | null;
  reported_mass: string;
  reported_unit: "kg" | "t";
  mass_kg: string;
  explicitly_approximate: boolean;
  source_url: string;
  source_locator: string;
  notes: string;
};

type DatasetState =
  | { status: "loading" | "error" }
  | { status: "ready"; rows: Observation[] };

const countryNames = new Intl.DisplayNames(["en"], { type: "region" });
const massFormat = new Intl.NumberFormat("en", { maximumFractionDigits: 8 });

export function IndustryData() {
  const [dataset, setDataset] = useState<DatasetState>({ status: "loading" });
  const [manufacturer, setManufacturer] = useState("");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/industry-data", { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error("Industry dataset unavailable");
        const rows: Observation[] = await response.json();
        if (!Array.isArray(rows)) throw new Error("Invalid industry dataset");
        if (!controller.signal.aborted) setDataset({ status: "ready", rows });
      })
      .catch(() => {
        if (!controller.signal.aborted) setDataset({ status: "error" });
      });
    return () => controller.abort();
  }, [attempt]);

  const rows = dataset.status === "ready" ? dataset.rows : [];
  const manufacturers = [...new Set(rows.map((row) => row.manufacturer))];
  const visibleRows = rows.filter((row) => !manufacturer || row.manufacturer === manufacturer);

  return (
    <div className="space-y-6">
      <WorkspacePageHeader
        title="Industry data"
        description="Historical injection molding data from public manufacturer reports. Resin family and contamination are unreported."
      />
      {dataset.status === "loading" && (
        <div role="status"><WorkspaceLoading message="Loading industry data…" /></div>
      )}
      {dataset.status === "error" && (
        <WorkspaceError
          title="Industry data unavailable"
          description="The historical dataset could not be loaded."
          onRetry={() => {
            setDataset({ status: "loading" });
            setAttempt((value) => value + 1);
          }}
        />
      )}
      {dataset.status === "ready" && (
        <>
          <label className="ws-field max-w-xs">
            <span className="ws-field__label">Manufacturer</span>
            <select
              className="p-2 text-sm"
              value={manufacturer}
              onChange={(event) => setManufacturer(event.target.value)}
            >
              <option value="">All manufacturers</option>
              {manufacturers.map((name) => <option key={name}>{name}</option>)}
            </select>
          </label>
          {visibleRows.length ? (
            <div className="ws-table-wrap" tabIndex={0} role="region" aria-label="Injection molding observations">
              <table className="ws-table">
                <caption className="sr-only">Company-reported injection molding observations</caption>
                <thead>
                  <tr>
                    <th scope="col">Site</th>
                    <th scope="col">Reporting period</th>
                    <th scope="col">Metric</th>
                    <th scope="col">Amount</th>
                    <th scope="col">Source</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleRows.map((row) => (
                    <tr key={row.observation_id}>
                      <td>
                        <strong>{row.manufacturer}</strong>
                        <div className="text-sm">{row.city}, {countryNames.of(row.country_code)}</div>
                      </td>
                      <td>{row.reporting_year ?? "Annual estimate, year unspecified"}</td>
                      <td>
                        <strong>{metricLabels[row.metric]}</strong>
                        <div className="text-sm">{row.notes}</div>
                      </td>
                      <td className="tabular-nums">
                        <strong className="whitespace-nowrap">
                          {row.explicitly_approximate && "≈ "}
                          {massFormat.format(Number(row.mass_kg))} kg
                        </strong>
                        {row.reported_unit !== "kg" && (
                          <div className="text-sm whitespace-nowrap">
                            Reported as {massFormat.format(Number(row.reported_mass))} {row.reported_unit}
                          </div>
                        )}
                      </td>
                      <td>
                        <a className="underline" href={row.source_url} target="_blank" rel="noreferrer">
                          {row.source_locator}
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <WorkspaceEmpty title="No observations" description="Choose a different manufacturer." />
          )}
        </>
      )}
    </div>
  );
}
