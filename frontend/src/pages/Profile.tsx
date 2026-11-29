import { useEffect, useState } from "react";
import { api, BrokerConnection, BrokerHealth, Profile as P } from "../lib/api";
import { Button, Card, CardHeader, Input, Label, PageHeader, Pill } from "../components/ui";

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
      display_name: p.display_name,
      risk_profile: p.risk_profile,
      communication_prefs: p.communication_prefs,
    });
    setP(updated);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  async function linkBroker() {
    const init = await api.post<{ state: string }>("/broker/link/initiate", { broker: "angelone" });
    await api.post("/broker/link/callback", { state: init.state, auth_code: "demo-auth-code" });
    await loadBroker();
  }
  async function unlinkBroker() {
    await api.post("/broker/unlink");
    await loadBroker();
  }

  if (!p) return <p className="py-12 text-center text-sm text-subtle">Loading profile…</p>;

  const status = broker?.status ?? "not_linked";

  return (
    <div className="space-y-6">
      <PageHeader title="Profile" subtitle="Your details, risk preference and broker connection." />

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
          <CardHeader title="Broker connection" action={<Pill tone={STATUS_TONE[status]}>{status.replace("_", " ")}</Pill>} />
          <p className="text-sm leading-relaxed text-muted">
            Connect a broker account to bring your real holdings and balances into fien.si.
          </p>

          {broker?.status === "active" ? (
            <div className="mt-5">
              <dl className="divide-y divide-line border-y border-line text-sm">
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">Broker</dt>
                  <dd className="uppercase text-ink">{broker.broker}</dd>
                </div>
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">Connection</dt>
                  <dd className={health?.healthy ? "text-gain" : "text-warn"}>{health?.status ?? "checking"}</dd>
                </div>
              </dl>
              <Button variant="danger" onClick={unlinkBroker} className="mt-5">
                Disconnect
              </Button>
            </div>
          ) : (
            <Button onClick={linkBroker} className="mt-5">
              Connect Angel One (demo)
            </Button>
          )}
        </Card>
      </div>
    </div>
  );
}
