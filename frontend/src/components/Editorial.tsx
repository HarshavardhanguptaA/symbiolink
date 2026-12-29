import { useRef } from "react";
import { Link, useLocation } from "react-router-dom";
import { ArrowDown, ArrowRight, ArrowUpRight, Layers3 } from "lucide-react";

export function Wordmark() {
  return (
    <Link className="wordmark" to="/" aria-label="SymbioLink home">
      <Layers3 aria-hidden size={27} />
      SymbioLink
    </Link>
  );
}
export interface EditorialCTAProps {
  to?: string;
  onClick?: () => void;
  children: React.ReactNode;
  size?: "sm" | "md" | "lg";
  direction?: "up-right" | "right" | "down";
  variant?: "default" | "inverted";
  className?: string;
  ariaLabel?: string;
  disabled?: boolean;
}

export function EditorialCTA({
  to,
  onClick,
  children,
  size = "md",
  direction = "up-right",
  variant = "default",
  className = "",
  ariaLabel,
  disabled = false,
}: EditorialCTAProps) {
  const iconSize = size === "lg" ? 18 : size === "sm" ? 15 : 16;
  const Icon =
    direction === "right"
      ? ArrowRight
      : direction === "down"
        ? ArrowDown
        : ArrowUpRight;

  const classes = [
    "editorial-cta",
    `editorial-cta--${size}`,
    `editorial-cta--${direction}`,
    variant === "inverted" ? "editorial-cta--inverted" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  const content = (
    <>
      <span className="editorial-cta__label">{children}</span>
      <span className="editorial-cta__circle" aria-hidden="true">
        <Icon className="editorial-cta__icon" size={iconSize} strokeWidth={1.5} />
      </span>
    </>
  );

  if (to) {
    return (
      <Link className={classes} to={to} aria-label={ariaLabel}>
        {content}
      </Link>
    );
  }

  return (
    <button
      type="button"
      className={classes}
      onClick={onClick}
      aria-label={ariaLabel}
      disabled={disabled}
    >
      {content}
    </button>
  );
}

export function Action({
  to,
  children,
  quiet = false,
  variant = "default",
  size = "md",
  direction = "up-right",
}: {
  to: string;
  children: React.ReactNode;
  quiet?: boolean;
  variant?: "default" | "inverted";
  size?: "sm" | "md" | "lg";
  direction?: "up-right" | "right" | "down";
}) {
  return (
    <EditorialCTA
      to={to}
      size={quiet && size === "md" ? "sm" : size}
      variant={variant}
      direction={direction}
    >
      {children}
    </EditorialCTA>
  );
}
export function PageHeader({
  section,
  title,
  children,
}: {
  section: string;
  title: string;
  children?: React.ReactNode;
}) {
  return (
    <header className="pagehead">
      <span className="kicker">{section}</span>
      <h1>{title}</h1>
      {children && <p>{children}</p>}
    </header>
  );
}
export const families = [
  ["PP", "Polypropylene", "Polyolefin"],
  ["HDPE", "High-density polyethylene", "Polyolefin"],
  ["LDPE", "Low-density polyethylene", "Polyolefin"],
  ["PET", "Polyethylene terephthalate", "Polyester"],
  ["PVC", "Polyvinyl chloride", "Vinyl polymer"],
] as const;
export function MaterialCard({
  family,
}: {
  family: (typeof families)[number];
}) {
  return (
    <Link to={"/app/library?material=" + family[0]} className="specimen">
      <img
        src={"/materials/" + family[0] + ".webp"}
        alt={family[1] + " illustrative material study"}
      />
      <div>
        <small>{family[2]}</small>
        <h3>
          {family[0]} <ArrowUpRight size={18} />
        </h3>
        <p>{family[1]}</p>
      </div>
    </Link>
  );
}
const publicLinks = [
  ["Platform", "/platform"],
  ["Marketplace", "/marketplace"],
  ["AI Matching", "/ai-matching"],
  ["About", "/about"],
] as const;

export function PublicNavigation({
  overlay = false,
  surface = "neutral",
}: {
  overlay?: boolean;
  surface?: "neutral" | "yellow";
}) {
  const menu = useRef<HTMLDialogElement>(null);
  const { pathname } = useLocation();
  const close = () => menu.current?.close();
  const mastClass = overlay
    ? "mast mast-overlay"
    : surface === "yellow"
      ? "mast mast-yellow"
      : "mast";
  return (
    <header className={mastClass}>
      <Wordmark />
      <nav className="mast-nav" aria-label="Public destinations">
        {publicLinks.map(([label, to]) => (
          <Link
            key={to}
            to={to}
            aria-current={pathname === to ? "page" : undefined}
          >
            {label}
          </Link>
        ))}
      </nav>
      <div className="mast-actions">
        <EditorialCTA to="/onboarding" size="sm" direction="right">
          Get started
        </EditorialCTA>
        <button
          className="menu-toggle mast-mobile-toggle"
          aria-haspopup="dialog"
          onClick={() => menu.current?.showModal()}
        >
          Menu <span aria-hidden>☰</span>
        </button>
      </div>
      <dialog ref={menu} className="menu-panel" aria-labelledby="menu-title">
        <div className="menu-top">
          <h2 id="menu-title">Explore SymbioLink</h2>
          <button className="menu-toggle" onClick={close}>
            Close ×
          </button>
        </div>
        <div className="menu-body">
          <nav aria-label="Mobile public destinations">
            {publicLinks.map(([label, to]) => (
              <Link
                key={to}
                to={to}
                onClick={close}
                aria-current={pathname === to ? "page" : undefined}
              >
                {label}
              </Link>
            ))}
            <Link to="/onboarding" onClick={close}>
              Get started
            </Link>
          </nav>
          <img src="/materials/cover.webp" alt="" />
        </div>
      </dialog>
    </header>
  );
}
export function PublicFooter() {
  return (
    <footer>
      <Wordmark />
      <span>Industrial material recovery for MSMEs</span>
      <EditorialCTA to="/app" size="sm" variant="inverted">
        Workspace
      </EditorialCTA>
    </footer>
  );
}
