import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api, BrokerConnection, BrokerFunds, BrokerHealth, BrokerHolding, Profile as P } from "../lib/api";
import { Button, Card, CardHeader, Input, Label, PageHeader, Pill, inr } from "../components/ui";

const RISK = ["conservative", "moderate", "aggressive"];
const STATUS_TONE: Record<string, string> = {
  active: "green",
  expired: "amber",
  revoked: "red",
  error: "red",
  linking: "blue",
  not_linked: "slate",
};

export default function Profile() {
  const [p, setP] = useState<P | null>(null);
  const [broker, setBroker] = useState<BrokerConnection | null>(null);
  const [health, setHealth] = useState<BrokerHealth | null>(null);
  const [saved, setSaved] = useState(false);
  const [holdings, setHoldings] = useState<BrokerHolding[] | null>(null);
  const [funds, setFunds] = useState<BrokerFunds | null>(null);
  const [brokerErr, setBrokerErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [params] = useSearchParams();
  const justConnected = params.get("broker") === "connected";

  async function loadBroker() {
    setBrokerErr(null);
    const h = await api.get<BrokerHealth>("/broker/me/health"); // also detects expired sessions
    setHealth(h);
    setBroker(await api.get<BrokerConnection>("/broker/me"));
    if (h.healthy) {
      api.get<BrokerHolding[]>("/broker/me/holdings").then(setHoldings).catch((e) => setBrokerErr(e.message));
      api.get<BrokerFunds>("/broker/me/funds").then(setFunds).catch((e) => setBrokerErr(e.message));
    } else {
      setHoldings(null);
      setFunds(null);
    }
  }
  useEffect(() => {
    api.get<P>("/profile/me").then(setP);
    loadBroker();
  }, []);

  async function save() {
    if (!p) return;
    const updated = await api.put<P>("/profile/me", {
      display_name: p.display_name,
      risk_profile: p.risk_profile,
      communication_prefs: p.communication_prefs,
    });
    setP(updated);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  async function linkBroker() {
    setBusy(true);
    setBrokerErr(null);
    try {
      // Off to Zerodha's own login page; it redirects back to /broker/callback.
      const init = await api.post<{ login_url: string }>("/broker/link/initiate", { broker: "zerodha" });
      window.location.assign(init.login_url);
    } catch (e: any) {
      setBrokerErr(e.message);
      setBusy(false);
    }
  }
  async function unlinkBroker() {
    await api.post("/broker/unlink");
    await loadBroker();
  }

  if (!p) return <p className="py-12 text-center text-sm text-subtle">Loading profile…</p>;

  const status = broker?.status ?? "not_linked";

  return (
    <div className="space-y-6">
      <PageHeader title="Profile" subtitle="Your details, risk preference and Zerodha connection." />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader title="Personal" />
          <div className="space-y-5">
            <div>
              <Label htmlFor="display-name">Display name</Label>
              <Input
                id="display-name"
                value={p.display_name ?? ""}
                onChange={(e) => setP({ ...p, display_name: e.target.value })}
              />
            </div>
            <div>
              <Label>Risk preference</Label>
              <div className="grid grid-cols-3 rounded-[3px] border border-line-strong" role="radiogroup">
                {RISK.map((r, i) => (
                  <button
                    key={r}
                    role="radio"
                    aria-checked={p.risk_profile === r}
                    onClick={() => setP({ ...p, risk_profile: r })}
                    className={`py-2 text-sm capitalize transition-colors ${i > 0 ? "border-l border-line-strong" : ""} ${
                      p.risk_profile === r ? "bg-brand-tint text-brand" : "text-muted hover:text-ink"
                    }`}
                  >
                    {r}
                  </button>
                ))}
              </div>
            </div>
            <Button onClick={save}>{saved ? "Saved ✓" : "Save changes"}</Button>
          </div>
        </Card>

        <Card>
          <CardHeader title="Zerodha" action={<Pill tone={STATUS_TONE[status]}>{status.replace("_", " ")}</Pill>} />
          {justConnected && broker?.status === "active" && (
            <p role="status" className="mb-4 rounded-[3px] border border-gain/20 bg-gain-tint px-3 py-2 text-sm text-gain">
              Zerodha connected.
            </p>
          )}

          {broker?.status === "active" ? (
            <div>
              <dl className="divide-y divide-line border-y border-line text-sm">
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">Client ID</dt>
                  <dd className="text-ink">{broker.external_account_id}</dd>
                </div>
                {broker.account_name && (
                  <div className="flex justify-between py-2.5">
                    <dt className="text-subtle">Name</dt>
                    <dd className="text-ink">{broker.account_name}</dd>
                  </div>
                )}
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">Session</dt>
                  <dd className={health?.healthy ? "text-gain" : "text-warn"}>
                    {health?.healthy ? "Active" : health?.detail ?? "Checking…"}
                  </dd>
                </div>
                {funds && (
                  <div className="flex justify-between py-2.5">
                    <dt className="text-subtle">Available cash (equity)</dt>
                    <dd className="tabular text-ink">{inr(funds.available_cash)}</dd>
                  </div>
                )}
              </dl>
              <p className="mt-3 text-xs text-subtle">
                Zerodha ends sessions every morning around 6 AM, so you'll need to reconnect after that.
              </p>
              <Button variant="danger" onClick={unlinkBroker} className="mt-5">
                Disconnect
              </Button>
            </div>
          ) : (
            <div>
              <p className="text-sm leading-relaxed text-muted">
                Connect your Zerodha account to see your real holdings and funds in fien.si. You log in on
                Zerodha's own site, so fien.si never sees your password.
              </p>
              {status === "expired" && <p className="mt-3 text-sm text-warn">{health?.detail}</p>}
              {status === "error" && broker?.last_error && <p className="mt-3 text-sm text-loss">{broker.last_error}</p>}
              <Button onClick={linkBroker} disabled={busy} className="mt-5">
                {busy ? "Opening Zerodha…" : status === "expired" ? "Reconnect Zerodha" : "Connect Zerodha"}
              </Button>
            </div>
          )}
          {brokerErr && <p className="mt-3 text-sm text-loss">{brokerErr}</p>}
        </Card>
      </div>

      {broker?.status === "active" && holdings && (
        <Card flush>
          <div className="flex items-center justify-between border-b border-line px-5 py-3">
            <h2 className="text-base font-medium">Zerodha holdings ({holdings.length})</h2>
            {holdings.length > 0 && (
              <span className="tabular text-sm text-muted">
                Current value {inr(holdings.reduce((t, h) => t + h.quantity * h.last_price, 0))}
              </span>
            )}
          </div>
          {holdings.length === 0 ? (
            <p className="px-5 py-10 text-center text-sm text-subtle">No holdings in this Zerodha account.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="tabular w-full text-sm">
                <thead>
                  <tr className="border-b border-line text-xs text-subtle">
                    <th className="px-5 py-2.5 text-left font-normal">Instrument</th>
                    <th className="px-5 py-2.5 text-right font-normal">Qty.</th>
                    <th className="px-5 py-2.5 text-right font-normal">Avg. cost</th>
                    <th className="px-5 py-2.5 text-right font-normal">LTP</th>
                    <th className="px-5 py-2.5 text-right font-normal">Cur. val</th>
                    <th className="px-5 py-2.5 text-right font-normal">P&amp;L</th>
                    <th className="px-5 py-2.5 text-right font-normal">Day chg.</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {holdings.map((h) => (
                    <tr key={`${h.exchange}:${h.symbol}`} className="hover:bg-surface">
                      <td className="px-5 py-3 text-ink">
                        {h.symbol} <span className="text-xs text-subtle">{h.exchange}</span>
                      </td>
                      <td className="px-5 py-3 text-right text-ink">{h.quantity}</td>
                      <td className="px-5 py-3 text-right text-ink">{h.average_price.toFixed(2)}</td>
                      <td className="px-5 py-3 text-right text-ink">{h.last_price.toFixed(2)}</td>
                      <td className="px-5 py-3 text-right text-ink">{(h.quantity * h.last_price).toFixed(2)}</td>
                      <td className={`px-5 py-3 text-right ${h.pnl >= 0 ? "text-gain" : "text-loss"}`}>{h.pnl.toFixed(2)}</td>
                      <td className={`px-5 py-3 text-right ${h.day_change_percentage >= 0 ? "text-gain" : "text-loss"}`}>
                        {h.day_change_percentage >= 0 ? "+" : ""}
                        {h.day_change_percentage.toFixed(2)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}
    </div>
  );
}
