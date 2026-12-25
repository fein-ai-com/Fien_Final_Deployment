import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api, BrokerConnection, DemoAccount, Holding } from "../lib/api";
import LiveTrade from "./LiveTrade";
import { Button, Card, Empty, Input, Label, PageHeader, inr } from "../components/ui";

function DemoTrade() {
  const [account, setAccount] = useState<DemoAccount | null>(null);
  const [holdings, setHoldings] = useState<Holding[]>([]);
  const [symbol, setSymbol] = useState("TCS");
  const [qty, setQty] = useState(10);
  const [price, setPrice] = useState(100);
  const [side, setSide] = useState<"buy" | "sell">("buy");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  async function refresh() {
    setAccount(await api.get<DemoAccount>("/demo/account"));
    setHoldings(await api.get<Holding[]>("/demo/holdings"));
  }
  useEffect(() => {
    refresh();
  }, []);

  async function placeOrder(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    try {
      await api.post("/demo/orders", { symbol, side, quantity: Number(qty), price: Number(price) });
      setMsg({ ok: true, text: `${side === "buy" ? "Bought" : "Sold"} ${qty} ${symbol} at ${inr(price)}` });
      await refresh();
    } catch (e: any) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(false);
    }
  }

  async function reset() {
    await api.post("/demo/reset");
    setMsg({ ok: true, text: "Demo account reset to ₹1,00,000" });
    refresh();
  }

  const isBuy = side === "buy";
  const invested = holdings.reduce((s, h) => s + h.quantity * h.avg_price, 0);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Demo trade"
        subtitle="Practise with ₹1,00,000 of simulated money. No real orders are placed."
        action={<Button variant="secondary" onClick={reset}>Reset account</Button>}
      />

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Order window */}
        <Card flush>
          <div className={`px-5 py-4 text-white ${isBuy ? "bg-brand-solid" : "bg-loss"}`}>
            <div className="flex items-center justify-between">
              <span className="font-medium">{isBuy ? "Buy" : "Sell"} {symbol || "—"}</span>
              <div className="flex rounded-[3px] bg-white/20 p-0.5 text-xs" role="tablist" aria-label="Order side">
                {(["buy", "sell"] as const).map((s) => (
                  <button
                    type="button"
                    role="tab"
                    aria-selected={side === s}
                    key={s}
                    onClick={() => setSide(s)}
                    className={`rounded-[2px] px-3 py-1 capitalize transition-colors ${
                      side === s ? "bg-card text-ink" : "text-white"
                    }`}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
            <p className="tabular mt-1 text-xs text-white/80">Available {inr(account?.cash_balance ?? 100000)}</p>
          </div>

          <form onSubmit={placeOrder} className="space-y-4 p-5">
            <div>
              <Label htmlFor="sym">Symbol</Label>
              <Input id="sym" value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} placeholder="eg: INFY" />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <Label htmlFor="qty">Qty.</Label>
                <Input id="qty" type="number" min={1} value={qty} onChange={(e) => setQty(Number(e.target.value))} />
              </div>
              <div>
                <Label htmlFor="price">Price (₹)</Label>
                <Input id="price" type="number" min={1} value={price} onChange={(e) => setPrice(Number(e.target.value))} />
              </div>
            </div>

            <div className="flex justify-between border-t border-line pt-3 text-sm">
              <span className="text-subtle">Order value</span>
              <span className="tabular text-ink">{inr(qty * price)}</span>
            </div>

            {msg && (
              <p
                role="status"
                className={`rounded-[3px] border px-3 py-2 text-sm ${
                  msg.ok ? "border-gain/20 bg-gain-tint text-gain" : "border-loss/20 bg-loss-tint text-loss"
                }`}
              >
                {msg.text}
              </p>
            )}

            <Button type="submit" variant={isBuy ? "primary" : "sell"} disabled={busy} className="w-full">
              {busy ? "Placing order…" : isBuy ? "Buy" : "Sell"}
            </Button>
          </form>
        </Card>

        {/* Holdings */}
        <Card flush className="lg:col-span-2">
          <div className="flex items-center justify-between border-b border-line px-5 py-3">
            <h2 className="text-base font-medium">Holdings ({holdings.length})</h2>
            {holdings.length > 0 && <span className="tabular text-sm text-muted">Invested {inr(invested)}</span>}
          </div>
          {holdings.length === 0 ? (
            <Empty title="You don't have any demo holdings." hint="Place a buy order to get started." />
          ) : (
            <div className="overflow-x-auto">
              <table className="tabular w-full text-sm">
                <thead>
                  <tr className="border-b border-line text-xs text-subtle">
                    <th className="px-5 py-2.5 text-left font-normal">Instrument</th>
                    <th className="px-5 py-2.5 text-right font-normal">Qty.</th>
                    <th className="px-5 py-2.5 text-right font-normal">Avg. cost</th>
                    <th className="px-5 py-2.5 text-right font-normal">Invested</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {holdings.map((h) => (
                    <tr key={h.symbol} className="hover:bg-surface">
                      <td className="px-5 py-3 text-ink">{h.symbol}</td>
                      <td className="px-5 py-3 text-right text-ink">{h.quantity}</td>
                      <td className="px-5 py-3 text-right text-ink">{inr(h.avg_price)}</td>
                      <td className="px-5 py-3 text-right text-ink">{inr(h.quantity * h.avg_price)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

// Demo trading is always available. With an active Zerodha connection, a switch
// offers live trading in the linked account (?mode=live keeps it on reload).
export default function Trade() {
  const [params, setParams] = useSearchParams();
  const [broker, setBroker] = useState<BrokerConnection | null>(null);

  useEffect(() => {
    api.get<BrokerConnection>("/broker/me").then(setBroker).catch(() => setBroker(null));
  }, []);

  const linked = broker?.status === "active";
  const live = linked && params.get("mode") === "live";

  const setMode = (m: "demo" | "live") => setParams(m === "live" ? { mode: "live" } : {}, { replace: true });

  return (
    <div className="space-y-6">
      {linked && (
        <div className="flex w-fit rounded-[3px] border border-line-strong text-sm" role="tablist" aria-label="Trading mode">
          {(["demo", "live"] as const).map((m, i) => (
            <button
              key={m}
              type="button"
              role="tab"
              aria-selected={(m === "live") === live}
              onClick={() => setMode(m)}
              className={`px-4 py-2 transition-colors ${i > 0 ? "border-l border-line-strong" : ""} ${
                (m === "live") === live ? "bg-brand-tint text-brand" : "text-muted hover:text-ink"
              }`}
            >
              {m === "demo" ? "Demo" : "Zerodha (live)"}
            </button>
          ))}
        </div>
      )}
      {live && broker ? (
        <>
          <PageHeader
            title="Trade on Zerodha"
            subtitle={`Real delivery orders in your Zerodha account ${broker.external_account_id ?? ""}. Real money.`}
          />
          <LiveTrade connection={broker} />
        </>
      ) : (
        <DemoTrade />
      )}
    </div>
  );
}
