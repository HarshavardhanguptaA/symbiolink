import { Outlet, useLocation } from "react-router-dom";
import { Sidebar } from "./Sidebar";
export function AppShell() {
  const { pathname, search } = useLocation();
  return (
    <div className="desk">
      <a href="#workspace-main" className="skip">
        Skip to content
      </a>
      <Sidebar />
      <main className="work" id="workspace-main" tabIndex={-1}>
        <div className="folio">
          SymbioLink <span>/</span> Workspace
        </div>
        <Outlet key={pathname + search} />
      </main>
    </div>
  );
}
