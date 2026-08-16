import { useEffect, useState } from "react";
import { api, Balance, DemoAccount, HealthReport, Onboarding, Summary } from "../lib/api";
import { Card, Pill, Stat, inr } from "../components/ui";
import { useAuth } from "../lib/auth";

export default function Dashboard() {
  const { user } = useAuth();
  const [balance, setBalance] = useState<Balance | null>(null);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [demo, setDemo] = useState<DemoAccount | null>(null);
  const [health, setHealth] = useState<HealthReport | null>(null);
  const [onb, setOnb] = useState<Onboarding | null>(null);

  useEffect(() => {
    api.get<Balance>("/funds/balance").then(setBalance).catch(() => {});
    api.get<Summary>("/portfolio/summary").then(setSummary).catch(() => {});
    api.get<DemoAccount>("/demo/account").then(setDemo).catch(() => {});
    api.get<HealthReport>("/health/me/latest").then(setHealth).catch(() => {});
    api.get<Onboarding>("/onboarding/me").then(setOnb).catch(() => {});
  }, []);

  const pl = summary?.total_unrealized_pl ?? 0;

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-white">Good day, {user?.full_name?.split(" ")[0] || "investor"} 👋</h1>
          <p className="mt-1 text-sm text-slate-400">Here's your money at a glance.</p>
        </div>
        {onb && (
          <div className="flex items-center gap-2 text-sm text-slate-400">
            Onboarding: <Pill tone="indigo">{onb.current_step}</Pill>
            <Pill tone={onb.kyc_status === "verified" ? "green" : "amber"}>KYC {onb.kyc_status}</Pill>
          </div>
        )}
      </header>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Stat label="Portfolio value" value={inr(summary?.total_value ?? 0)} sub={`Cost ${inr(summary?.total_cost ?? 0)}`} />
        <Stat
          label="Unrealized P/L"
          value={inr(pl)}
          accent={pl >= 0 ? "text-emerald-400" : "text-rose-400"}
          sub={pl >= 0 ? "▲ in profit" : "▼ in loss"}
        />
        <Stat label="Available funds" value={inr(balance?.available_balance ?? 0)} sub={`${inr(balance?.pending_deposits ?? 0)} pending`} />
        <Stat label="Demo cash" value={inr(demo?.cash_balance ?? 0)} sub="paper trading" accent="text-violet-300" />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <h2 className="mb-4 text-sm font-semibold text-slate-200">Allocation</h2>
          {summary && summary.allocation.length > 0 ? (
            <div className="space-y-3">
              {summary.allocation.map((a) => (
                <div key={a.sector}>
                  <div className="mb-1 flex justify-between text-sm">
                    <span className="text-slate-300">{a.sector}</span>
                    <span className="text-slate-400">{(a.weight * 100).toFixed(1)}%</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                    <div className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-violet-500" style={{ width: `${a.weight * 100}%` }} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <Empty text="No holdings yet. Holdings sync here once you trade." />
          )}
        </Card>

        <Card>
          <h2 className="mb-4 text-sm font-semibold text-slate-200">Financial health</h2>
          {health ? (
            <div className="text-center">
              <div className="relative mx-auto grid h-28 w-28 place-items-center">
                <svg className="absolute inset-0 -rotate-90" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="44" fill="none" stroke="#1e293b" strokeWidth="8" />
                  <circle cx="50" cy="50" r="44" fill="none" stroke="url(#g)" strokeWidth="8" strokeLinecap="round"
                    strokeDasharray={`${(health.score / 100) * 276} 276`} />
                  <defs><linearGradient id="g"><stop offset="0%" stopColor="#6366f1" /><stop offset="100%" stopColor="#a855f7" /></linearGradient></defs>
                </svg>
                <div>
                  <p className="text-3xl font-semibold text-white">{health.score}</p>
                  <p className="text-[10px] uppercase tracking-wide text-slate-500">/ 100</p>
                </div>
              </div>
              <p className="mt-3 capitalize"><Pill tone={health.score >= 60 ? "green" : "amber"}>{health.band.replace("_", " ")}</Pill></p>
            </div>
          ) : (
            <Empty text="Run an assessment on the Financial Health page." />
          )}
        </Card>
      </div>
    </div>
  );
}

function Empty({ text }: { text: string }) {
  return <p className="py-8 text-center text-sm text-slate-500">{text}</p>;
}
