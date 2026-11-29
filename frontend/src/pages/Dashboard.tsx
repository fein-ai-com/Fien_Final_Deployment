import { useEffect, useState } from "react";
import { api, Balance, DemoAccount, HealthReport, Onboarding, Summary } from "../lib/api";
import { Button, Card, Pill, Stat, inr } from "../components/ui";
import { useAuth } from "../lib/auth";
import { Link } from "react-router-dom";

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
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
            <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">Live Trading Session</span>
          </div>
          <h1 className="mt-1 text-4xl text-white">
            Welcome back, {user?.full_name?.split(" ")[0] || "Trader"}
          </h1>
          <p className="mt-0.5 text-xs text-[#8C95A5]">
            Real-time portfolio metrics, algorithmic health checks, and simulated cash reserves.
          </p>
        </div>

        {onb && (
          <div className="flex items-center gap-2 text-xs">
            <span className="text-[#8C95A5]">Status:</span>
            <Pill tone="green">KYC {onb.kyc_status}</Pill>
            <Pill tone="indigo">{onb.current_step}</Pill>
          </div>
        )}
      </header>

      {/* Stats Overview */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Stat
          label="Portfolio Value"
          value={inr(summary?.total_value ?? 0)}
          sub={`Cost Basis: ${inr(summary?.total_cost ?? 0)}`}
        />
        <Stat
          label="Unrealized P/L"
          value={inr(pl)}
          accent={pl >= 0 ? "text-[#5EEAD4] drop-shadow-[0_0_10px_rgba(94,234,212,0.4)]" : "text-[#F2736B]"}
          sub={pl >= 0 ? "▲ In Profit" : "▼ In Loss"}
        />
        <Stat
          label="Available Funds"
          value={inr(balance?.available_balance ?? 0)}
          sub={`${inr(balance?.pending_deposits ?? 0)} pending cleared`}
        />
        <Stat
          label="Demo Paper Cash"
          value={inr(demo?.cash_balance ?? 100000)}
          sub="Risk-free simulation pool"
          accent="text-white"
        />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        {/* Allocation Section */}
        <Card className="lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-white">Asset Allocation</h2>
            <Link to="/market" className="text-xs text-[#5EEAD4] hover:underline">
              Trade Instruments →
            </Link>
          </div>

          {summary && summary.allocation.length > 0 ? (
            <div className="space-y-3.5">
              {summary.allocation.map((a) => (
                <div key={a.sector}>
                  <div className="mb-1.5 flex justify-between text-xs">
                    <span className="font-medium text-[#C9CED8]">{a.sector}</span>
                    <span className="font-semibold text-[#5EEAD4]">{(a.weight * 100).toFixed(1)}%</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-[#121721]">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-[#5EEAD4] to-[#2C9C8C] shadow-[0_0_8px_rgba(94,234,212,0.3)] transition-all duration-500"
                      style={{ width: `${a.weight * 100}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="py-12 text-center">
              <p className="text-sm text-[#8C95A5]">No active assets in live portfolio.</p>
              <p className="mt-1 text-xs text-[#8C95A5]">
                You can try test orders right away in the Demo Trading environment.
              </p>
              <Link to="/trade">
                <Button className="mt-4 text-xs">Go to Demo Trade</Button>
              </Link>
            </div>
          )}
        </Card>

        {/* Financial Health Ring */}
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-white">Financial Health</h2>
            <Link to="/health" className="text-xs text-[#5EEAD4] hover:underline">
              View Audit →
            </Link>
          </div>

          {health ? (
            <div className="text-center py-2">
              <div className="relative mx-auto grid h-32 w-32 place-items-center">
                <svg className="absolute inset-0 -rotate-90" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="42" fill="none" stroke="#121721" strokeWidth="8" />
                  <circle
                    cx="50"
                    cy="50"
                    r="42"
                    fill="none"
                    stroke="#5EEAD4"
                    strokeWidth="8"
                    strokeLinecap="round"
                    style={{ filter: "drop-shadow(0 0 6px rgba(94,234,212,0.6))" }}
                    strokeDasharray={`${(health.score / 100) * 264} 264`}
                  />
                </svg>
                <div>
                  <p className="text-3xl font-extrabold tracking-tight text-white">{health.score}</p>
                  <p className="text-[10px] font-semibold uppercase tracking-widest text-[#8C95A5]">/ 100</p>
                </div>
              </div>
              <p className="mt-4 capitalize">
                <Pill tone={health.score >= 60 ? "green" : "amber"}>
                  {health.band.replace("_", " ")}
                </Pill>
              </p>
            </div>
          ) : (
            <div className="py-10 text-center">
              <p className="text-sm text-[#8C95A5]">No score evaluated yet.</p>
              <Link to="/health">
                <Button variant="outline" className="mt-4 text-xs">
                  Run Diagnostic Assessment
                </Button>
              </Link>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
