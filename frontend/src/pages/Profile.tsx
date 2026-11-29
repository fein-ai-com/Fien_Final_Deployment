import { useEffect, useState } from "react";
import { api, BrokerConnection, BrokerHealth, Profile as P } from "../lib/api";
import { Button, Card, Input, Label, Pill } from "../components/ui";

const RISK = ["conservative", "moderate", "aggressive"];
const STATUS_TONE: Record<string, string> = {
  active: "green",
  expired: "amber",
  revoked: "red",
  error: "red",
  linking: "indigo",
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

  if (!p) return <p className="text-[#8C95A5] py-12 text-center text-sm">Loading investor profile…</p>;

  return (
    <div className="space-y-6">
      <header>
        <div className="flex items-center gap-2">
          <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
          <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">Settings & Security</span>
        </div>
        <h1 className="mt-1 text-4xl text-white">Profile & Preferences</h1>
        <p className="mt-0.5 text-xs text-[#8C95A5]">Risk appetite, goals, broker connection and communications.</p>
      </header>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 text-sm font-bold uppercase tracking-wider text-white">Your Profile</h2>
          <div className="space-y-4">
            <div>
              <Label>Display Name</Label>
              <Input
                value={p.display_name ?? ""}
                onChange={(e) => setP({ ...p, display_name: e.target.value })}
              />
            </div>
            <div>
              <Label>Risk Appetite</Label>
              <div className="flex gap-2">
                {RISK.map((r) => (
                  <button
                    key={r}
                    onClick={() => setP({ ...p, risk_profile: r })}
                    className={`flex-1 rounded-xl py-2 text-xs font-bold uppercase tracking-wider transition ${
                      p.risk_profile === r
                        ? "bg-[#5EEAD4] text-[#04211D] shadow-[0_0_12px_rgba(94,234,212,0.3)]"
                        : "border border-white/10 bg-[#0D1016] text-[#8C95A5] hover:text-white"
                    }`}
                  >
                    {r}
                  </button>
                ))}
              </div>
            </div>

            <Button onClick={save} className="w-full mt-2">
              {saved ? "Saved Successfully ✓" : "Save Changes"}
            </Button>
          </div>
        </Card>

        {/* Broker Linking */}
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-white">Broker Bridge</h2>
            <Pill tone={STATUS_TONE[broker?.status ?? "not_linked"]}>
              {broker?.status ?? "not linked"}
            </Pill>
          </div>

          <div className="space-y-4 text-xs">
            <p className="text-[#8C95A5] leading-relaxed">
              Connect external brokers (AngelOne, Zerodha) to mirror actual portfolio balances into the fien.si engine.
            </p>

            {broker?.status === "active" ? (
              <div className="rounded-xl border border-white/5 bg-[#121721] p-4 space-y-2">
                <div className="flex justify-between">
                  <span className="text-[#8C95A5]">Broker:</span>
                  <span className="font-semibold text-white uppercase">{broker.broker}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[#8C95A5]">Health:</span>
                  <span className="font-semibold text-[#5EEAD4]">{health?.status ?? "healthy"}</span>
                </div>
                <Button variant="danger" onClick={unlinkBroker} className="w-full mt-3">
                  Disconnect Broker
                </Button>
              </div>
            ) : (
              <Button onClick={linkBroker} className="w-full">
                Connect AngelOne (Demo OAuth)
              </Button>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
