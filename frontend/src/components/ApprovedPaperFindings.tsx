import type { ApprovedFinding } from "../types";

export function ApprovedPaperFindings({ findings }: { findings: ApprovedFinding[] }) {
  if (!findings.length) return null;

  return (
    <section className="mt-3 space-y-2 text-sm">
      <h4 className="font-semibold">Approved paper findings</h4>
      <ul className="space-y-3">
        {findings.map((finding) => (
          <li key={finding._id}>
            <p><strong>{finding.label}.</strong> {finding.summary}</p>
            <a className="underline" href={finding.url} target="_blank" rel="noreferrer">
              {finding.locator} ({finding.doi})
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}
