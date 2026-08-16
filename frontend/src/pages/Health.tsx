import { useState } from "react";
import { api, HealthReport } from "../lib/api";
import { Button, Card, Input, Label, Pill } from "../components/ui";

const FIELDS: { key: string; label: string; def: number }[] = [
  { key: "monthly_income", label: "Monthly income", def: 100000 },
  { key: "monthly_expenses", label: "Monthly expenses", def: 55000 },
  { key: "monthly_debt_payment", label: "Monthly debt payment", def: 8000 },
  { key: "total_debt", label: "Total debt", def: 200000 },
  { key: "emergency_fund", label: "Emergency fund", def: 200000 },
  { key: "savings", label: "Savings", def: 300000 },
  { key: "goal_amount", label: "Goal amount", def: 1000000 },
  { key: "goal_horizon_months", label: "Goal horizon (months)", def: 36 },
];

const DIM_LABEL: Record<string, string> = {
  cashflow: "Cashflow", emergency_readiness: "Emergency readiness",
  debt_burden: "Debt burden", protection: "Protection", goal_readiness: "Goal readiness",
};

export default function Health() {
  const [vals, setVals] = useState<Record<string, number>>(Object.fromEntries(FIELDS.map((f) => [f.key, f.def])));
  const [insurance, setInsurance] = useState(true);
  const [dependents, setDependents] = useState(1);
  const [report, setReport] = useState<HealthReport | null>(null);
  const [busy, setBusy] = useState(false);

  async function assess() {
    setBusy(true);
    try {
      setReport(await api.post<HealthReport>("/health/assess", {
        ...vals, has_insurance: insurance, dependents,
      }));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-white">Financial Health</h1>
        <p className="mt-1 text-sm text-slate-400">Self-reported snapshot scored across five dimensions.</p>
      </header>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 text-sm font-semibold text-slate-200">Your numbers (₹)</h2>
          <div className="grid grid-cols-2 gap-3">
            {FIELDS.map((f) => (
              <div key={f.key}>
                <Label>{f.label}</Label>
                <Input type="number" value={vals[f.key]} onChange={(e) => setVals((v) => ({ ...v, [f.key]: +e.target.value }))} />
              </div>
            ))}
            <div>
              <Label>Dependents</Label>
              <Input type="number" min={0} value={dependents} onChange={(e) => setDependents(+e.target.value)} />
            </div>
            <label className="flex items-end gap-2 pb-2.5 text-sm text-slate-300">
              <input type="checkbox" checked={insurance} onChange={(e) => setInsurance(e.target.checked)} className="h-4 w-4 accent-indigo-500" />
              Has insurance
            </label>
          </div>
          <Button onClick={assess} disabled={busy} className="mt-4 w-full">{busy ? "Scoring…" : "Assess my health"}</Button>
        </Card>

        <Card>
          <h2 className="mb-4 text-sm font-semibold text-slate-200">Result</h2>
          {!report ? (
            <p className="py-12 text-center text-sm text-slate-500">Fill in your numbers and run an assessment.</p>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center gap-4">
                <div className="text-4xl font-semibold text-white">{report.score}<span className="text-base text-slate-500">/100</span></div>
                <Pill tone={report.score >= 60 ? "green" : report.score >= 40 ? "amber" : "red"}>{report.band.replace("_", " ")}</Pill>
              </div>

              <div className="space-y-2.5">
                {Object.entries(report.dimensions).map(([k, v]) => (
                  <div key={k}>
                    <div className="mb-1 flex justify-between text-xs"><span className="text-slate-400">{DIM_LABEL[k] ?? k}</span><span className="text-slate-400">{v}</span></div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                      <div className={`h-full rounded-full ${v >= 60 ? "bg-emerald-500" : v >= 40 ? "bg-amber-500" : "bg-rose-500"}`} style={{ width: `${v}%` }} />
                    </div>
                  </div>
                ))}
              </div>

              {report.actions.length > 0 && (
                <div>
                  <p className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-400">Prioritized actions</p>
                  <ul className="space-y-1 text-sm text-slate-300">
                    {report.actions.map((a, i) => <li key={i} className="flex gap-2"><span className="text-indigo-400">→</span>{a}</li>)}
                  </ul>
                </div>
              )}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
