import { useEffect, useState } from "react";
import { api, BrokerConnection, BrokerHealth, Profile as P } from "../lib/api";
import { Button, Card, Input, Label, Pill, inr } from "../components/ui";

const RISK = ["conservative", "moderate", "aggressive"];
const STATUS_TONE: Record<string, string> = { active: "green", expired: "amber", revoked: "red", error: "red", linking: "indigo", not_linked: "slate" };

export default function Profile() {
  const [p, setP] = useState<P | null>(null);
  const [broker, setBroker] = useState<BrokerConnection | null>(null);
  const [health, setHealth] = useState<BrokerHealth | null>(null);
  const [saved, setSaved] = useState(false);

  async function loadBroker() {
    setBroker(await api.get<BrokerConnection>("/broker/me"));
    setHealth(await api.get<BrokerHealth>("/broker/me/health"));
  }
  useEffect(() => {
    api.get<P>("/profile/me").then(setP);
    loadBroker();
  }, []);

  async function save() {
    if (!p) return;
    const updated = await api.put<P>("/profile/me", {
      display_name: p.display_name, risk_profile: p.risk_profile,
      communication_prefs: p.communication_prefs,
    });
    setP(updated);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  // Simulated broker OAuth: initiate -> auto-complete the callback.
  async function linkBroker() {
    const init = await api.post<{ state: string }>("/broker/link/initiate", { broker: "angelone" });
    await api.post("/broker/link/callback", { state: init.state, auth_code: "demo-auth-code" });
    await loadBroker();
  }
  async function unlinkBroker() {
    await api.post("/broker/unlink");
    await loadBroker();
  }

  if (!p) return <p className="text-slate-500">Loading…</p>;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-white">Profile & Preferences</h1>
        <p className="mt-1 text-sm text-slate-400">Risk appetite, goals, broker connection and communications.</p>
      </header>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 text-sm font-semibold text-slate-200">Your profile</h2>
          <div className="space-y-4">
            <div><Label>Display name</Label><Input value={p.display_name ?? ""} onChange={(e) => setP({ ...p, display_name: e.target.value })} /></div>
            <div>
              <Label>Risk profile</Label>
              <div className="flex gap-2">
                {RISK.map((r) => (
                  <button key={r} onClick={() => setP({ ...p, risk_profile: r })}
                    className={`flex-1 rounded-xl border px-3 py-2 text-sm capitalize transition ${
                      p.risk_profile === r ? "border-indigo-500 bg-indigo-500/15 text-white" : "border-slate-700 text-slate-400 hover:text-slate-200"
                    }`}>{r}</button>
                ))}
              </div>
            </div>
            <div>
              <Label>Communications</Label>
              <div className="space-y-2">
                {(["email", "push", "marketing"] as const).map((k) => (
                  <label key={k} className="flex items-center justify-between rounded-lg bg-slate-950/50 px-3 py-2 text-sm capitalize text-slate-300">
                    {k}
                    <input type="checkbox" className="h-4 w-4 accent-indigo-500"
                      checked={p.communication_prefs[k]}
                      onChange={(e) => setP({ ...p, communication_prefs: { ...p.communication_prefs, [k]: e.target.checked } })} />
                  </label>
                ))}
              </div>
            </div>
            <Button onClick={save} className="w-full">{saved ? "Saved ✓" : "Save changes"}</Button>
          </div>
        </Card>

        <div className="space-y-4">
          <Card>
            <h2 className="mb-3 text-sm font-semibold text-slate-200">Broker connection</h2>
            {broker && (
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-slate-300 capitalize">{broker.broker}</span>
                  <Pill tone={STATUS_TONE[broker.status]}>{broker.status.replace("_", " ")}</Pill>
                </div>
                {health && <p className="text-sm text-slate-400">{health.detail}</p>}
                {broker.external_account_id && <p className="text-xs text-slate-500">Account: {broker.external_account_id}</p>}
                {health?.healthy ? (
                  <Button onClick={unlinkBroker} className="w-full from-rose-500 to-rose-600 hover:from-rose-400 hover:to-rose-500">Unlink broker</Button>
                ) : (
                  <Button onClick={linkBroker} className="w-full">Link broker (demo OAuth)</Button>
                )}
              </div>
            )}
          </Card>

          <Card>
            <h2 className="mb-3 text-sm font-semibold text-slate-200">Goals</h2>
            {p.goals.length === 0 ? (
              <p className="py-4 text-center text-sm text-slate-500">No goals yet.</p>
            ) : (
              <ul className="space-y-2">
                {p.goals.map((g, i) => (
                  <li key={i} className="flex justify-between rounded-lg bg-slate-950/50 px-3 py-2 text-sm">
                    <span className="text-slate-200">{g.name}</span>
                    <span className="text-slate-400">{inr(g.target_amount)} · {g.horizon_months}mo</span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}
