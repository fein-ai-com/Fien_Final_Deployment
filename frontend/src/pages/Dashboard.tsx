import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, Balance, DemoAccount, HealthReport, Onboarding, Summary } from "../lib/api";
import { Button, Card, CardHeader, Empty, Pill, Stat, inr } from "../components/ui";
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
  const cost = summary?.total_cost ?? 0;
  const plPct = cost > 0 ? (pl / cost) * 100 : 0;

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line pb-5">
        <h1 className="text-2xl font-normal">Hi, {user?.full_name?.split(" ")[0] || "there"}</h1>
        {onb && (
          <div className="flex items-center gap-2 text-xs text-subtle">
            <span>KYC</span>
            <Pill tone={onb.kyc_status === "verified" ? "green" : "amber"}>{onb.kyc_status.replace("_", " ")}</Pill>
            <span className="ml-2">Onboarding</span>
            <Pill tone="blue">{onb.current_step.replace("_", " ")}</Pill>
          </div>
        )}
      </div>

      {/* Key numbers */}
      <section className="grid gap-y-6 sm:grid-cols-2 lg:grid-cols-4 lg:divide-x lg:divide-line">
        <div className="lg:pr-6">
          <Stat label="Portfolio value" value={inr(summary?.total_value ?? 0)} sub={`Invested ${inr(cost)}`} />
        </div>
        <div className="lg:px-6">
          <Stat
            label="Unrealised P&L"
            value={inr(pl)}
            tone={pl > 0 ? "gain" : pl < 0 ? "loss" : undefined}
            sub={cost > 0 ? `${plPct >= 0 ? "+" : ""}${plPct.toFixed(2)}%` : "No open positions"}
          />
        </div>
        <div className="lg:px-6">
          <Stat
            label="Available funds"
            value={inr(balance?.available_balance ?? 0)}
            sub={`${inr(balance?.pending_deposits ?? 0)} pending`}
          />
        </div>
        <div className="lg:pl-6">
          <Stat label="Demo cash" value={inr(demo?.cash_balance ?? 100000)} sub="Simulated money" />
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader
            title="Allocation by sector"
            action={<Link to="/market" className="text-sm text-brand hover:text-ink">Market</Link>}
          />
          {summary && summary.allocation.length > 0 ? (
            <ul className="space-y-4">
              {summary.allocation.map((a) => (
                <li key={a.sector}>
                  <div className="mb-1.5 flex justify-between text-sm">
                    <span className="text-ink">{a.sector}</span>
                    <span className="tabular text-muted">
                      {inr(a.value)} · {(a.weight * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-line">
                    <div className="h-full rounded-full bg-brand-solid" style={{ width: `${a.weight * 100}%` }} />
                  </div>
                </li>
              ))}
            </ul>
          ) : (
            <Empty title="You don't have any holdings yet." hint="Try placing orders with simulated money first.">
              <Link to="/trade">
                <Button className="mt-5">Start demo trading</Button>
              </Link>
            </Empty>
          )}
        </Card>

        <Card>
          <CardHeader
            title="Financial health"
            action={<Link to="/health" className="text-sm text-brand hover:text-ink">Details</Link>}
          />
          {health ? (
            <div className="py-2 text-center">
              <div className="relative mx-auto grid h-32 w-32 place-items-center">
                <svg className="absolute inset-0 -rotate-90" viewBox="0 0 100 100" aria-hidden="true">
                  <circle cx="50" cy="50" r="42" fill="none" stroke="var(--line)" strokeWidth="7" />
                  <circle
                    cx="50" cy="50" r="42" fill="none" stroke="var(--color-brand)" strokeWidth="7"
                    strokeLinecap="round" strokeDasharray={`${(health.score / 100) * 264} 264`}
                  />
                </svg>
                <p className="tabular text-3xl font-light text-ink-strong">
                  {health.score}
                  <span className="text-sm text-subtle">/100</span>
                </p>
              </div>
              <div className="mt-4">
                <Pill tone={health.score >= 60 ? "green" : "amber"}>{health.band.replace("_", " ")}</Pill>
              </div>
            </div>
          ) : (
            <Empty title="No score yet." hint="Answer a few questions to see how your finances are doing.">
              <Link to="/health">
                <Button variant="outline" className="mt-5">Check your score</Button>
              </Link>
            </Empty>
          )}
        </Card>
      </div>
    </div>
  );
}
