import { useState } from "react";
import { Link, Outlet, useLocation } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  Box,
  Cpu,
  Factory,
  FileText,
  Layers,
  Layers3,
  LayoutDashboard,
  Menu,
  Recycle,
  RefreshCw,
  Settings,
  Share2,
  ShoppingBag,
  Target,
  X,
} from "lucide-react";
import { useProfile } from "../../context/ProfileContext";
import { Breadcrumbs, StatusIndicator } from "./WorkspaceUI";

interface NavItem {
  label: string;
  to: string;
  aliases?: string[];
  icon: React.ComponentType<{ size?: number; className?: string }>;
}

interface NavGroup {
  group: string;
  items: NavItem[];
}

const navGroups: NavGroup[] = [
  {
    group: "OVERVIEW",
    items: [{ label: "Dashboard", to: "/app", icon: LayoutDashboard }],
  },
  {
    group: "MY INDUSTRY",
    items: [
      {
        label: "Industry profile",
        to: "/app/industry-profile",
        aliases: ["/app/profile"],
        icon: Factory,
      },
      {
        label: "Products & processes",
        to: "/app/products",
        icon: Box,
      },
      {
        label: "Raw materials",
        to: "/app/materials",
        icon: Layers,
      },
      {
        label: "Waste streams",
        to: "/app/waste-streams",
        aliases: ["/app/waste"],
        icon: Recycle,
      },
      {
        label: "Material demands",
        to: "/app/material-demands",
        aliases: ["/app/demands"],
        icon: Target,
      },
    ],
  },
  {
    group: "INTELLIGENCE",
    items: [
      {
        label: "AI Matching",
        to: "/app/ai-matching",
        aliases: ["/app/opportunities", "/app/recommendation"],
        icon: Cpu,
      },
      {
        label: "Internal recovery",
        to: "/app/internal-recovery",
        icon: RefreshCw,
      },
      {
        label: "External reuse",
        to: "/app/external-reuse",
        icon: Share2,
      },
    ],
  },
  {
    group: "KNOWLEDGE",
    items: [
      {
        label: "Marketplace",
        to: "/app/marketplace",
        icon: ShoppingBag,
      },
      {
        label: "Material library",
        to: "/app/material-library",
        aliases: ["/app/library"],
        icon: BookOpen,
      },
      {
        label: "Scientific evidence",
        to: "/app/scientific-evidence",
        aliases: ["/app/evidence"],
        icon: FileText,
      },
    ],
  },
  {
    group: "MANAGEMENT",
    items: [
      {
        label: "Settings",
        to: "/app/settings",
        icon: Settings,
      },
    ],
  },
];

function isNavItemActive(pathname: string, item: NavItem): boolean {
  if (item.to === "/app") {
    return pathname === "/app" || pathname === "/app/";
  }
  if (pathname === item.to || pathname.startsWith(item.to + "/")) {
    return true;
  }
  if (item.aliases) {
    return item.aliases.some(
      (a) => pathname === a || pathname.startsWith(a + "/"),
    );
  }
  return false;
}

function getCurrentPageLabel(pathname: string): string {
  for (const g of navGroups) {
    for (const item of g.items) {
      if (isNavItemActive(pathname, item)) return item.label;
    }
  }
  return "Workspace";
}

export function WorkspaceLayout() {
  const { pathname, search } = useLocation();
  const { profile } = useProfile();
  const [mobileOpen, setMobileOpen] = useState(false);

  const currentLabel = getCurrentPageLabel(pathname);
  const isDemoCompany = profile.company_name === "Kovai Polymer Systems";

  const sidebarContent = (
    <div className="ws-sidebar__inner">
      <div className="ws-sidebar__brand">
        <Link to="/app" className="ws-brand-link" onClick={() => setMobileOpen(false)}>
          <span className="ws-brand-mark" aria-hidden="true">
            <Layers3 size={18} />
          </span>
          <span>SymbioLink</span>
        </Link>
        <button
          type="button"
          className="ws-sidebar__close"
          onClick={() => setMobileOpen(false)}
          aria-label="Close navigation"
        >
          <X size={18} />
        </button>
      </div>

      <nav className="ws-sidebar__nav" aria-label="Workspace navigation">
        {navGroups.map((group) => (
          <div key={group.group} className="ws-nav-group">
            <div className="ws-nav-group__label">{group.group}</div>
            {group.items.map((item) => {
              const Icon = item.icon;
              const active = isNavItemActive(pathname, item);
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  aria-current={active ? "page" : undefined}
                  className={`ws-nav-item ${active ? "is-active" : ""}`}
                  onClick={() => setMobileOpen(false)}
                >
                  <Icon size={16} />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>
        ))}
      </nav>

      <div className="ws-sidebar__footer">
        <div className="ws-facility-card">
          <div className="ws-facility-card__eyebrow">Active Facility</div>
          <div className="ws-facility-card__name">
            {profile.company_name || "No facility profile"}
          </div>
          {isDemoCompany && (
            <div style={{ marginTop: "0.4rem" }}>
              <StatusIndicator tone="demo">Demo Profile</StatusIndicator>
            </div>
          )}
        </div>
        <Link to="/" className="ws-back-website">
          <ArrowLeft size={14} />
          <span>Back to website</span>
        </Link>
      </div>
    </div>
  );

  return (
    <div className="workspace-theme ws-shell">
      <a href="#workspace-main" className="skip">
        Skip to content
      </a>

      <aside className="ws-sidebar ws-sidebar--desktop">{sidebarContent}</aside>

      {mobileOpen && (
        <div
          className="ws-sidebar-backdrop"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      )}
      <aside
        className={`ws-sidebar ws-sidebar--mobile ${mobileOpen ? "is-open" : ""}`}
        aria-label="Mobile workspace navigation"
      >
        {sidebarContent}
      </aside>

      <div className="ws-main-col">
        <header className="ws-topbar">
          <div className="ws-topbar__left">
            <button
              type="button"
              className="ws-mobile-trigger"
              onClick={() => setMobileOpen(true)}
              aria-label="Open workspace menu"
            >
              <Menu size={18} />
            </button>
            <Breadcrumbs
              items={[
                { label: "Workspace", to: "/app" },
                ...(pathname !== "/app" ? [{ label: currentLabel }] : []),
              ]}
            />
          </div>
          <div className="ws-topbar__right">
            {isDemoCompany && (
              <StatusIndicator tone="demo">Demo mode</StatusIndicator>
            )}
            <Link to="/onboarding" className="ws-topbar__link">
              Onboarding
            </Link>
            <Link to="/" className="ws-topbar__link">
              Public site
            </Link>
          </div>
        </header>

        <main id="workspace-main" className="ws-content" tabIndex={-1}>
          <Outlet key={pathname + search} />
        </main>
      </div>
    </div>
  );
}
