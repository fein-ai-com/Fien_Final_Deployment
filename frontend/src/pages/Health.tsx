import { useState } from "react";
import { api, HealthReport } from "../lib/api";
import { Button, Card, CardHeader, Empty, Input, Label, PageHeader, Pill } from "../components/ui";

const FIELDS: { key: string; label: string; def: number }[] = [
  { key: "monthly_income", label: "Monthly income", def: 100000 },
  { key: "monthly_expenses", label: "Monthly expenses", def: 55000 },
  { key: "monthly_debt_payment", label: "Monthly loan payments", def: 8000 },
  { key: "total_debt", label: "Total debt", def: 200000 },
  { key: "emergency_fund", label: "Emergency fund", def: 200000 },
  { key: "savings", label: "Other savings", def: 300000 },
  { key: "goal_amount", label: "Goal amount", def: 1000000 },
  { key: "goal_horizon_months", label: "Goal timeline (months)", def: 36 },
];

const DIM_LABEL: Record<string, string> = {
  cashflow: "Cash flow",
  emergency_readiness: "Emergency readiness",
  debt_burden: "Debt burden",
  protection: "Protection",
  goal_readiness: "Goal readiness",
};

export default function Health() {
  const [vals, setVals] = useState<Record<string, number>>(Object.fromEntries(FIELDS.map((f) => [f.key, f.def])));
  const [insurance, setInsurance] = useState(true);
  const [dependents, setDependents] = useState(1);
  const [report, setReport] = useState<HealthReport | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function assess(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      setReport(await api.post<HealthReport>("/health/assess", { ...vals, has_insurance: insurance, dependents }));
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Financial health"
        subtitle="A score out of 100 across five areas, based on the numbers you enter."
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader title="Your numbers (₹)" />
          <form onSubmit={assess}>
            <div className="grid grid-cols-2 gap-4">
              {FIELDS.map((f) => (
                <div key={f.key}>
                  <Label htmlFor={f.key}>{f.label}</Label>
                  <Input
                    id={f.key}
                    type="number"
                    min={0}
                    value={vals[f.key]}
                    onChange={(e) => setVals((v) => ({ ...v, [f.key]: +e.target.value }))}
                  />
                </div>
              ))}
              <div>
                <Label htmlFor="dependents">Dependents</Label>
                <Input id="dependents" type="number" min={0} value={dependents} onChange={(e) => setDependents(+e.target.value)} />
              </div>
              <label className="flex cursor-pointer items-end gap-2 pb-2.5 text-sm text-ink">
                <input
                  type="checkbox"
                  checked={insurance}
                  onChange={(e) => setInsurance(e.target.checked)}
                  className="h-4 w-4 accent-brand"
                />
                I have health or term insurance
              </label>
            </div>
            {err && <p className="mt-4 text-sm text-loss">{err}</p>}
            <Button type="submit" disabled={busy} className="mt-6 w-full">
              {busy ? "Calculating…" : "Calculate score"}
            </Button>
          </form>
        </Card>

        <Card>
          <CardHeader title="Your score" />
          {report ? (
            <div className="space-y-6">
              <div className="flex items-end justify-between">
                <p className="tabular text-5xl font-light text-ink-strong">
                  {report.score}
                  <span className="text-base text-subtle"> / 100</span>
                </p>
                <Pill tone={report.score >= 60 ? "green" : "amber"}>{report.band.replace("_", " ")}</Pill>
              </div>

              <ul className="space-y-3.5">
                {Object.entries(report.dimensions || {}).map(([k, score]) => (
                  <li key={k}>
                    <div className="mb-1.5 flex justify-between text-sm">
                      <span className="text-ink">{DIM_LABEL[k] || k}</span>
                      <span className="tabular text-muted">{score}</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-line">
                      <div className="h-full rounded-full bg-brand-solid" style={{ width: `${score}%` }} />
                    </div>
                  </li>
                ))}
              </ul>

              <div className="border-t border-line pt-4">
                <p className="mb-2 text-sm font-medium text-ink">What to work on</p>
                {report.actions?.length > 0 ? (
                  <ol className="list-decimal space-y-1.5 pl-5 text-sm text-muted">
                    {report.actions.map((a: string, i: number) => (
                      <li key={i}>{a}</li>
                    ))}
                  </ol>
                ) : (
                  <p className="text-sm text-muted">Nothing urgent. Keep reviewing your numbers as things change.</p>
                )}
              </div>
              <p className="text-xs text-subtle">Based on the figures you entered. Educational only, not financial advice.</p>
            </div>
          ) : (
            <Empty title="No score yet" hint="Fill in your numbers and select Calculate score." />
          )}
        </Card>
      </div>
    </div>
  );
}
