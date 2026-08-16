import { useEffect, useState } from "react";
import { api, DemoAccount, Holding } from "../lib/api";
import { Button, Card, Input, Label, Pill, inr } from "../components/ui";

export default function Trade() {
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
  useEffect(() => { refresh(); }, []);

  async function placeOrder(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    try {
      await api.post("/demo/orders", { symbol, side, quantity: Number(qty), price: Number(price) });
      setMsg({ ok: true, text: `${side === "buy" ? "Bought" : "Sold"} ${qty} ${symbol} @ ${inr(price)}` });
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

  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">Demo Trade</h1>
          <p className="mt-1 text-sm text-slate-400">Practice with simulated cash — zero risk.</p>
        </div>
        <button onClick={reset} className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-400 hover:text-slate-200">Reset account</button>
      </header>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-1">
          <p className="text-xs uppercase tracking-wide text-slate-400">Demo cash</p>
          <p className="mt-2 text-3xl font-semibold text-violet-300">{inr(account?.cash_balance ?? 0)}</p>

          <form onSubmit={placeOrder} className="mt-5 space-y-3">
            <div className="flex rounded-xl bg-slate-950/60 p-1">
              {(["buy", "sell"] as const).map((s) => (
                <button type="button" key={s} onClick={() => setSide(s)}
                  className={`flex-1 rounded-lg py-2 text-sm font-medium capitalize transition ${
                    side === s ? (s === "buy" ? "bg-emerald-500/20 text-emerald-300" : "bg-rose-500/20 text-rose-300") : "text-slate-400"
                  }`}>{s}</button>
              ))}
            </div>
            <div><Label>Symbol</Label><Input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} /></div>
            <div className="grid grid-cols-2 gap-3">
              <div><Label>Quantity</Label><Input type="number" min={1} value={qty} onChange={(e) => setQty(+e.target.value)} /></div>
              <div><Label>Price</Label><Input type="number" min={1} value={price} onChange={(e) => setPrice(+e.target.value)} /></div>
            </div>
            <div className="flex items-center justify-between text-sm text-slate-400">
              <span>Order value</span><span className="font-medium text-slate-200">{inr(qty * price)}</span>
            </div>
            <Button type="submit" disabled={busy} className="w-full">{busy ? "Placing…" : `${side === "buy" ? "Buy" : "Sell"} ${symbol}`}</Button>
            {msg && <p className={`rounded-lg px-3 py-2 text-sm ${msg.ok ? "bg-emerald-500/10 text-emerald-400" : "bg-rose-500/10 text-rose-400"}`}>{msg.text}</p>}
          </form>
        </Card>

        <Card className="lg:col-span-2">
          <h2 className="mb-3 text-sm font-semibold text-slate-200">Holdings</h2>
          {holdings.length === 0 ? (
            <p className="py-10 text-center text-sm text-slate-500">No positions yet. Place a buy order to get started.</p>
          ) : (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs uppercase tracking-wide text-slate-500">
                  <th className="pb-2">Symbol</th><th className="pb-2 text-right">Qty</th>
                  <th className="pb-2 text-right">Avg price</th><th className="pb-2 text-right">Cost basis</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {holdings.map((h) => (
                  <tr key={h.symbol}>
                    <td className="py-2.5"><Pill tone="indigo">{h.symbol}</Pill></td>
                    <td className="py-2.5 text-right text-slate-200">{h.quantity}</td>
                    <td className="py-2.5 text-right text-slate-300">{inr(h.avg_price)}</td>
                    <td className="py-2.5 text-right text-slate-300">{inr(h.avg_price * h.quantity)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Card>
      </div>
    </div>
  );
}
