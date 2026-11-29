import { useState } from "react";
import { api, HealthReport } from "../lib/api";
import { Button, Card, Input, Label, Pill } from "../components/ui";

const FIELDS: { key: string; label: string; def: number }[] = [
  { key: "monthly_income", label: "Monthly Income", def: 100000 },
  { key: "monthly_expenses", label: "Monthly Expenses", def: 55000 },
  { key: "monthly_debt_payment", label: "Monthly Debt Payment", def: 8000 },
  { key: "total_debt", label: "Total Debt", def: 200000 },
  { key: "emergency_fund", label: "Emergency Fund", def: 200000 },
  { key: "savings", label: "Liquid Savings", def: 300000 },
  { key: "goal_amount", label: "Target Goal Amount", def: 1000000 },
  { key: "goal_horizon_months", label: "Goal Horizon (Months)", def: 36 },
];

const DIM_LABEL: Record<string, string> = {
  cashflow: "Cashflow",
  emergency_readiness: "Emergency Readiness",
  debt_burden: "Debt Burden",
  protection: "Protection",
  goal_readiness: "Goal Readiness",
};

export default function Health() {
  const [vals, setVals] = useState<Record<string, number>>(
    Object.fromEntries(FIELDS.map((f) => [f.key, f.def]))
  );
  const [insurance, setInsurance] = useState(true);
  const [dependents, setDependents] = useState(1);
  const [report, setReport] = useState<HealthReport | null>(null);
  const [busy, setBusy] = useState(false);

  async function assess() {
    setBusy(true);
    try {
      setReport(
        await api.post<HealthReport>("/health/assess", {
          ...vals,
          has_insurance: insurance,
          dependents,
        })
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <div className="flex items-center gap-2">
          <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
          <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">Diagnostic Engine</span>
        </div>
        <h1 className="mt-1 text-4xl text-white">Financial Health Audit</h1>
        <p className="mt-0.5 text-xs text-[#8C95A5]">
          Algorithmic 5-dimension scoring covering emergency buffers, liabilities, and goal horizons.
        </p>
      </header>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 text-sm font-bold uppercase tracking-wider text-white">Financial Inputs (₹)</h2>
          <div className="grid grid-cols-2 gap-3">
            {FIELDS.map((f) => (
              <div key={f.key}>
                <Label>{f.label}</Label>
                <Input
                  type="number"
                  value={vals[f.key]}
                  onChange={(e) => setVals((v) => ({ ...v, [f.key]: +e.target.value }))}
                />
              </div>
            ))}
            <div>
              <Label>Dependents</Label>
              <Input
                type="number"
                min={0}
                value={dependents}
                onChange={(e) => setDependents(+e.target.value)}
              />
            </div>
            <label className="flex items-end gap-2 pb-2.5 text-xs text-[#C9CED8] cursor-pointer">
              <input
                type="checkbox"
                checked={insurance}
                onChange={(e) => setInsurance(e.target.checked)}
                className="h-4 w-4 rounded accent-[#5EEAD4]"
              />
              Has Health / Term Cover
            </label>
          </div>

          <Button onClick={assess} disabled={busy} className="w-full mt-5">
            {busy ? "Computing Health Score…" : "Run Full Diagnostic"}
          </Button>
        </Card>

        {/* Results Card */}
        <Card>
          <h2 className="mb-4 text-sm font-bold uppercase tracking-wider text-white">Audit Assessment</h2>
          {report ? (
            <div className="space-y-6">
              <div className="flex items-center justify-between border-b border-white/10 pb-4">
                <div>
                  <p className="text-4xl font-extrabold tracking-tight text-white">
                    {report.score}
                    <span className="text-sm font-normal text-[#8C95A5]"> / 100</span>
                  </p>
                  <p className="mt-1 text-xs text-[#8C95A5]">Overall Resilience Band</p>
                </div>
                <Pill tone={report.score >= 60 ? "green" : "amber"}>
                  {report.band.replace("_", " ").toUpperCase()}
                </Pill>
              </div>

              {/* Dimension scores */}
              <div className="space-y-3">
                {Object.entries(report.dimensions || {}).map(([k, score]) => (
                  <div key={k}>
                    <div className="mb-1 flex justify-between text-xs">
                      <span className="text-[#C9CED8] font-medium">{DIM_LABEL[k] || k}</span>
                      <span className="font-semibold text-[#5EEAD4]">{score} / 100</span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-[#121721]">
                      <div
                        className="h-full rounded-full bg-[#5EEAD4] shadow-[0_0_8px_rgba(94,234,212,0.4)]"
                        style={{ width: `${score}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              {/* Recommendations */}
              {report.actions && report.actions.length > 0 && (
                <div className="rounded-xl border border-white/5 bg-[#121721] p-3.5">
                  <p className="text-xs font-bold uppercase tracking-wider text-[#8C95A5] mb-2">
                    Actionable Insights
                  </p>
                  <ul className="list-disc pl-4 space-y-1 text-xs text-[#C9CED8]">
                    {report.actions.map((r: string, i: number) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ) : (
            <div className="py-20 text-center text-sm text-[#8C95A5]">
              <p>Configure parameters on the left and run diagnostic to view report.</p>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
