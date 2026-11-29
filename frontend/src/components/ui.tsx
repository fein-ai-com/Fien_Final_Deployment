import { ReactNode } from "react";

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <div className={`rise fein-card p-5 shadow-lg shadow-black/40 ${className}`}>
      {children}
    </div>
  );
}

export function Button({
  children,
  variant = "primary",
  className = "",
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "outline" | "danger" }) {
  const variants = {
    primary:
      "bg-[#5EEAD4] text-[#04211D] font-semibold hover:bg-[#8AF2E2] hover:shadow-[0_0_20px_rgba(94,234,212,0.4)] active:scale-[0.98]",
    secondary:
      "bg-[#121721] text-[#EEF0F4] border border-white/10 hover:bg-[#1A202B] hover:border-[#5EEAD4]/30 active:scale-[0.98]",
    outline:
      "border border-[#5EEAD4]/40 text-[#5EEAD4] hover:bg-[#5EEAD4]/10 active:scale-[0.98]",
    danger:
      "bg-[#F2736B]/15 text-[#F2736B] border border-[#F2736B]/30 hover:bg-[#F2736B]/25 active:scale-[0.98]",
  };

  return (
    <button
      {...props}
      className={`inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed ${variants[variant]} ${className}`}
    >
      {children}
    </button>
  );
}

export function Input(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={`w-full rounded-xl border border-white/10 bg-[#0D1016]/90 px-3.5 py-2.5 text-sm text-[#EEF0F4] placeholder-neutral-500 outline-none transition focus:border-[#5EEAD4] focus:ring-2 focus:ring-[#5EEAD4]/25 ${props.className ?? ""}`}
    />
  );
}

export function Label({ children }: { children: ReactNode }) {
  return (
    <label className="mb-1.5 block text-xs font-medium uppercase tracking-wider text-[#8C95A5]">
      {children}
    </label>
  );
}

export function Stat({
  label,
  value,
  sub,
  accent,
}: {
  label: string;
  value: string;
  sub?: string;
  accent?: string;
}) {
  return (
    <Card className="relative overflow-hidden group">
      <div className="absolute -top-12 -right-12 h-24 w-24 rounded-full bg-[#5EEAD4]/5 blur-2xl group-hover:bg-[#5EEAD4]/10 transition-all pointer-events-none" />
      <p className="text-xs font-medium uppercase tracking-wider text-[#8C95A5]">{label}</p>
      <p className={`mt-2 text-2xl font-bold tracking-tight ${accent ?? "text-white"}`}>{value}</p>
      {sub && <p className="mt-1 text-xs text-[#8C95A5]">{sub}</p>}
    </Card>
  );
}

export function Pill({ children, tone = "default" }: { children: ReactNode; tone?: string }) {
  const tones: Record<string, string> = {
    default: "bg-[#121721] text-[#C9CED8] border border-white/5",
    slate: "bg-[#121721] text-[#C9CED8] border border-white/5",
    green: "bg-[#5EEAD4]/15 text-[#5EEAD4] border border-[#5EEAD4]/30",
    amber: "bg-[#D9C28F]/15 text-[#D9C28F] border border-[#D9C28F]/25",
    red: "bg-[#F2736B]/15 text-[#F2736B] border border-[#F2736B]/25",
    indigo: "bg-[#5EEAD4]/20 text-[#5EEAD4] border border-[#5EEAD4]/40 font-medium",
  };

  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${tones[tone] ?? tones.default}`}
    >
      {children}
    </span>
  );
}

export const inr = (n: number) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n);
