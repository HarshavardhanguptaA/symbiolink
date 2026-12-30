import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { AlertCircle, ArrowUpRight, CheckCircle2, ChevronRight, Info, Loader2 } from "lucide-react";

export interface BreadcrumbItem {
  label: string;
  to?: string;
}

export function Breadcrumbs({ items }: { items: BreadcrumbItem[] }) {
  return (
    <nav aria-label="Breadcrumb" className="ws-breadcrumbs">
      {items.map((item, i) => (
        <span key={`${item.label}-${i}`} className="ws-breadcrumbs__item">
          {i > 0 && <ChevronRight size={13} aria-hidden="true" />}
          {item.to ? (
            <Link to={item.to}>{item.label}</Link>
          ) : (
            <span aria-current="page">{item.label}</span>
          )}
        </span>
      ))}
    </nav>
  );
}

export function WorkspacePageHeader({
  section,
  title,
  description,
  actions,
}: {
  section?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
}) {
  return (
    <header className="ws-pagehead">
      <div>
        {section && <span className="ws-kicker">{section}</span>}
        <h1 className="ws-title">{title}</h1>
        {description && <p className="ws-subtitle">{description}</p>}
      </div>
      {actions && <div className="ws-pagehead__actions">{actions}</div>}
    </header>
  );
}

export function MetricCard({
  label,
  value,
  sublabel,
  to,
  accent = false,
  icon,
}: {
  label: string;
  value: string | number;
  sublabel?: string;
  to?: string;
  accent?: boolean;
  icon?: ReactNode;
}) {
  const inner = (
    <div className={`ws-metric ${accent ? "ws-metric--accent" : ""}`}>
      <div className="ws-metric__top">
        <span className="ws-metric__icon" aria-hidden="true">{icon}</span>
        <strong className="ws-metric__value">{value}</strong>
        {to && <ArrowUpRight className="ws-metric__arrow" size={16} aria-hidden="true" />}
      </div>
      <span className="ws-metric__label">{label}</span>
      {sublabel && <span className="ws-metric__sub">{sublabel}</span>}
    </div>
  );
  return to ? (
    <Link to={to} className="ws-metric-link">
      {inner}
    </Link>
  ) : (
    inner
  );
}

export function StatusIndicator({
  tone = "neutral",
  children,
}: {
  tone?: "neutral" | "info" | "success" | "warning" | "danger" | "demo";
  children: ReactNode;
}) {
  const Icon =
    tone === "success"
      ? CheckCircle2
      : tone === "danger" || tone === "warning"
        ? AlertCircle
        : Info;
  return (
    <span className={`ws-badge ws-badge--${tone}`}>
      <Icon size={12} aria-hidden="true" />
      <span>{children}</span>
    </span>
  );
}

export function PrimaryButton({
  children,
  onClick,
  type = "button",
  disabled = false,
  className = "",
}: {
  children: ReactNode;
  onClick?: () => void;
  type?: "button" | "submit";
  disabled?: boolean;
  className?: string;
}) {
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`ws-btn ws-btn--primary ${className}`.trim()}
    >
      {children}
    </button>
  );
}

export function SecondaryButton({
  children,
  onClick,
  type = "button",
  disabled = false,
  className = "",
}: {
  children: ReactNode;
  onClick?: () => void;
  type?: "button" | "submit";
  disabled?: boolean;
  className?: string;
}) {
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`ws-btn ws-btn--secondary ${className}`.trim()}
    >
      {children}
    </button>
  );
}

export function DestructiveButton({
  children,
  onClick,
  disabled = false,
  className = "",
}: {
  children: ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  className?: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={`ws-btn ws-btn--danger ${className}`.trim()}
    >
      {children}
    </button>
  );
}

export function FormField({
  label,
  required = false,
  hint,
  error,
  children,
}: {
  label: string;
  required?: boolean;
  hint?: string;
  error?: string;
  children: ReactNode;
}) {
  return (
    <div className="ws-field">
      <label className="ws-field__label">
        {label}
        {required && <span className="ws-field__req" aria-hidden="true"> *</span>}
      </label>
      {children}
      {hint && !error && <div className="ws-field__hint">{hint}</div>}
      {error && (
        <div className="ws-field__error" role="alert">
          {error}
        </div>
      )}
    </div>
  );
}

export function ConfirmationDialog({
  open,
  title,
  message,
  confirmLabel = "Confirm",
  destructive = false,
  onConfirm,
  onCancel,
}: {
  open: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  destructive?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  if (!open) return null;
  return (
    <div className="ws-modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="ws-modal-title">
      <div className="ws-modal">
        <h2 id="ws-modal-title" className="ws-modal__title">{title}</h2>
        <p className="ws-modal__body">{message}</p>
        <div className="ws-modal__actions">
          <SecondaryButton onClick={onCancel}>Cancel</SecondaryButton>
          {destructive ? (
            <DestructiveButton onClick={onConfirm}>{confirmLabel}</DestructiveButton>
          ) : (
            <PrimaryButton onClick={onConfirm}>{confirmLabel}</PrimaryButton>
          )}
        </div>
      </div>
    </div>
  );
}

export function WorkspaceLoading({ message = "Loading workspace data..." }: { message?: string }) {
  return (
    <div className="ws-state">
      <Loader2 size={22} className="animate-spin text-brand" aria-hidden="true" />
      <p>{message}</p>
    </div>
  );
}

export function WorkspaceEmpty({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="ws-state">
      <h3>{title}</h3>
      <p>{description}</p>
      {action && <div className="ws-state__action">{action}</div>}
    </div>
  );
}

export function WorkspaceError({
  title = "Unable to load data",
  description,
  onRetry,
}: {
  title?: string;
  description: string;
  onRetry?: () => void;
}) {
  return (
    <div className="ws-state ws-state--error" role="alert">
      <AlertCircle size={22} className="text-danger" aria-hidden="true" />
      <h3>{title}</h3>
      <p>{description}</p>
      {onRetry && (
        <div className="ws-state__action">
          <SecondaryButton onClick={onRetry}>Retry</SecondaryButton>
        </div>
      )}
    </div>
  );
}
