import { Link, useLocation, useNavigate } from "react-router-dom";
import { Wordmark } from "./Editorial";
const groups = [
  ["Overview", [["Dashboard", "/app"]]],
  [
    "My industry",
    [
      ["Industry profile", "/app/profile"],
      ["Products & processes", "/app/products"],
      ["Raw materials", "/app/materials"],
      ["Waste streams", "/app/waste"],
      ["Material demands", "/app/demands"],
    ],
  ],
  [
    "Intelligence",
    [
      ["AI Matching", "/ai-matching"],
      ["AI recommendations", "/app/opportunities"],
      ["Internal recovery", "/app/opportunities?mode=internal"],
      ["Industrial symbiosis", "/app/opportunities?mode=external"],
    ],
  ],
  [
    "Knowledge",
    [
      ["Marketplace", "/marketplace"],
      ["Material library", "/app/library"],
      ["Scientific evidence", "/app/evidence"],
    ],
  ],
  ["Management", [["Settings", "/app/settings"]]],
] as const;
export function Sidebar() {
  const loc = useLocation(),
    navigate = useNavigate();
  const path =
    loc.pathname + (loc.pathname === "/app/opportunities" ? loc.search : "");
  return (
    <aside className="rail">
      <Wordmark />
      <nav aria-label="Workspace">
        {groups.map(([group, items]) => (
          <section key={group}>
            <h2>{group}</h2>
            {items.map(([label, to]) => (
              <Link
                key={to}
                aria-current={path === to ? "page" : undefined}
                to={to}
              >
                {label}
              </Link>
            ))}
          </section>
        ))}
      </nav>
      <select
        aria-label="Go to page"
        value={path}
        onChange={(e) => navigate(e.target.value)}
      >
        {path === "/app/recommendation" && (
          <option value={path}>Recommendation detail</option>
        )}
        {groups.map(([group, items]) => (
          <optgroup label={group} key={group}>
            {items.map(([label, to]) => (
              <option key={to} value={to}>
                {label}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
    </aside>
  );
}
