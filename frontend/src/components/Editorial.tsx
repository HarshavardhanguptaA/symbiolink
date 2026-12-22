import { useRef } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, Layers3 } from "lucide-react";

export function Wordmark() {
  return (
    <Link className="wordmark" to="/" aria-label="SymbioLink home">
      <Layers3 aria-hidden size={27} />
      SymbioLink
    </Link>
  );
}
export function Action({
  to,
  children,
  quiet = false,
}: {
  to: string;
  children: React.ReactNode;
  quiet?: boolean;
}) {
  return (
    <Link className={quiet ? "textlink" : "action"} to={to}>
      {children}
      <ArrowUpRight aria-hidden size={16} />
    </Link>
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
export function PublicNavigation() {
  const menu = useRef<HTMLDialogElement>(null);
  const close = () => menu.current?.close();
  return (
    <header className="mast">
      <Wordmark />
      <div className="mast-actions">
        <Action to="/app">Open workspace</Action>
        <button
          className="menu-toggle"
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
          <nav aria-label="Public destinations">
            <a href="#platform" onClick={close}>
              Platform
            </a>
            <Link to="/app/library" onClick={close}>
              Material library
            </Link>
            <a href="#method" onClick={close}>
              How it works
            </a>
            <a href="#about" onClick={close}>
              About
            </a>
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
