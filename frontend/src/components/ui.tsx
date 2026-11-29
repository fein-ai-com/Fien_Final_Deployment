import { ReactNode } from "react";

export function Card({
  children,
  className = "",
  flush = false,
}: {
  children: ReactNode;
  className?: string;
  /** No inner padding: for tables, lists and full-bleed headers. */
  flush?: boolean;
}) {
  return (
    <div className={`rounded border border-line bg-card ${flush ? "overflow-hidden" : "p-5"} ${className}`}>
      {children}
    </div>
  );
}

/** Section heading inside a card: title on the left, optional action on the right. */
export function CardHeader({ title, action }: { title: string; action?: ReactNode }) {
  return (
    <div className="mb-4 flex items-center justify-between gap-3 border-b border-line pb-3">
      <h2 className="text-base font-medium text-ink">{title}</h2>
      {action}
    </div>
  );
}

export function PageHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-4 pb-2">
      <div>
        <h1 className="text-2xl font-normal text-ink">{title}</h1>
        {subtitle && <p className="mt-1 text-sm text-muted">{subtitle}</p>}
      </div>
      {action}
    </header>
  );
}

type Variant = "primary" | "secondary" | "outline" | "danger" | "sell";

export function Button({
  children,
  variant = "primary",
  className = "",
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant }) {
  const variants: Record<Variant, string> = {
    primary: "bg-brand-solid text-white hover:bg-brand-solid-hover",
    secondary: "border border-line-strong bg-card text-ink hover:border-subtle",
    outline: "border border-brand bg-card text-brand hover:bg-brand-tint",
    danger: "border border-loss bg-card text-loss hover:bg-loss-tint",
    sell: "bg-loss text-white hover:brightness-95",
  };
  return (
    <button
      {...props}
      className={`inline-flex items-center justify-center gap-2 rounded-[3px] px-5 py-2.5 text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-50 ${variants[variant]} ${className}`}
    >
      {children}
    </button>
  );
}

export function Input(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={`w-full rounded-[3px] border border-line-strong bg-card px-3 py-2.5 text-sm text-ink placeholder-subtle outline-none transition-colors focus:border-brand ${props.className ?? ""}`}
    />
  );
}

export function Label({ children, htmlFor }: { children: ReactNode; htmlFor?: string }) {
  return (
    <label htmlFor={htmlFor} className="mb-1.5 block text-xs text-muted">
      {children}
    </label>
  );
}

export function Stat({
  label,
  value,
  sub,
  tone,
}: {
  label: string;
  value: string;
  sub?: ReactNode;
  tone?: "gain" | "loss";
}) {
  const color = tone === "gain" ? "text-gain" : tone === "loss" ? "text-loss" : "text-ink-strong";
  return (
    <div>
      <p className="text-xs text-subtle">{label}</p>
      <p className={`tabular mt-1 text-[1.75rem] font-light leading-tight ${color}`}>{value}</p>
      {sub && <p className="mt-1 text-xs text-muted">{sub}</p>}
    </div>
  );
}

export function Pill({ children, tone = "default" }: { children: ReactNode; tone?: string }) {
  const tones: Record<string, string> = {
    default: "bg-surface text-muted border-line",
    slate: "bg-surface text-muted border-line",
    blue: "bg-brand-tint text-brand border-brand/20",
    indigo: "bg-brand-tint text-brand border-brand/20",
    green: "bg-gain-tint text-gain border-gain/20",
    amber: "bg-warn-tint text-warn border-warn/20",
    red: "bg-loss-tint text-loss border-loss/20",
  };
  return (
    <span
      className={`inline-flex items-center rounded-[3px] border px-2 py-0.5 text-[11px] font-medium capitalize ${tones[tone] ?? tones.default}`}
    >
      {children}
    </span>
  );
}

export function Empty({ title, hint, children }: { title: string; hint?: string; children?: ReactNode }) {
  return (
    <div className="py-12 text-center">
      <p className="text-sm text-ink">{title}</p>
      {hint && <p className="mx-auto mt-1 max-w-sm text-xs text-subtle">{hint}</p>}
      {children}
    </div>
  );
}

export const inr = (n: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n);
