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
  useEffect(() => {
    refresh();
  }, []);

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
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
            <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">Simulated Sandbox</span>
          </div>
          <h1 className="mt-1 text-4xl text-white">Demo Trading</h1>
          <p className="mt-0.5 text-xs text-[#8C95A5]">
            Practice orders, test execution latency, and test strategies with ₹1,00,000 paper cash.
          </p>
        </div>
        <button
          onClick={reset}
          className="rounded-xl border border-white/10 bg-[#0D1016] px-3.5 py-2 text-xs font-medium text-[#C9CED8] transition hover:border-[#5EEAD4]/40 hover:text-white"
        >
          Reset Balance
        </button>
      </header>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Order Terminal */}
        <Card className="lg:col-span-1">
          <p className="text-xs font-semibold uppercase tracking-wider text-[#8C95A5]">Available Demo Cash</p>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-[#5EEAD4] drop-shadow-[0_0_10px_rgba(94,234,212,0.3)]">
            {inr(account?.cash_balance ?? 100000)}
          </p>

          <form onSubmit={placeOrder} className="mt-6 space-y-4">
            <div className="flex rounded-xl bg-[#090B10] p-1 border border-white/5">
              {(["buy", "sell"] as const).map((s) => (
                <button
                  type="button"
                  key={s}
                  onClick={() => setSide(s)}
                  className={`flex-1 rounded-lg py-2 text-xs font-bold uppercase tracking-wider transition ${
                    side === s
                      ? s === "buy"
                        ? "bg-[#5EEAD4] text-[#04211D] shadow-[0_0_12px_rgba(94,234,212,0.35)]"
                        : "bg-[#F2736B] text-white shadow-[0_0_12px_rgba(239,68,68,0.35)]"
                      : "text-[#8C95A5] hover:text-white"
                  }`}
                >
                  {s}
                </button>
              ))}
            </div>

            <div>
              <Label>Symbol</Label>
              <Input value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} placeholder="e.g. INFY, TCS" />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <Label>Quantity</Label>
                <Input type="number" min={1} value={qty} onChange={(e) => setQty(Number(e.target.value))} />
              </div>
              <div>
                <Label>Limit Price (₹)</Label>
                <Input type="number" min={1} value={price} onChange={(e) => setPrice(Number(e.target.value))} />
              </div>
            </div>

            <div className="rounded-xl border border-white/5 bg-[#0D1016] p-3 text-xs flex justify-between">
              <span className="text-[#8C95A5]">Total Order Value:</span>
              <span className="font-semibold text-white">{inr(qty * price)}</span>
            </div>

            {msg && (
              <p
                className={`rounded-xl border px-3.5 py-2.5 text-xs font-medium ${
                  msg.ok
                    ? "border-[#5EEAD4]/30 bg-[#5EEAD4]/10 text-[#5EEAD4]"
                    : "border-[#F2736B]/30 bg-[#F2736B]/10 text-[#F2736B]"
                }`}
              >
                {msg.text}
              </p>
            )}

            <Button
              type="submit"
              disabled={busy}
              className={`w-full py-3 text-sm font-bold ${
                side === "buy"
                  ? "bg-[#5EEAD4] text-[#04211D]"
                  : "bg-[#F2736B] text-white hover:bg-[#F2736B] hover:shadow-[0_0_15px_rgba(239,68,68,0.4)]"
              }`}
            >
              {busy ? "Transacting…" : `${side.toUpperCase()} ${symbol}`}
            </Button>
          </form>
        </Card>

        {/* Live Holdings Table */}
        <Card className="lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-white">Open Simulated Holdings</h2>
            <Pill tone="green">{holdings.length} Positions</Pill>
          </div>

          {holdings.length === 0 ? (
            <div className="py-16 text-center">
              <p className="text-sm text-[#8C95A5]">No demo holdings open right now.</p>
              <p className="mt-1 text-xs text-[#8C95A5]">
                Execute a BUY order using the terminal on the left to start building your simulated portfolio.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-white/10 text-[#8C95A5] font-semibold uppercase tracking-wider">
                    <th className="pb-3">Instrument</th>
                    <th className="pb-3 text-right">Quantity</th>
                    <th className="pb-3 text-right">Avg Price</th>
                    <th className="pb-3 text-right">Current Value</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {holdings.map((h) => (
                    <tr key={h.symbol} className="hover:bg-white/[0.02]">
                      <td className="py-3 font-semibold text-white">{h.symbol}</td>
                      <td className="py-3 text-right text-[#C9CED8]">{h.quantity}</td>
                      <td className="py-3 text-right text-[#C9CED8]">{inr(h.avg_price)}</td>
                      <td className="py-3 text-right font-medium text-[#5EEAD4]">
                        {inr(h.quantity * h.avg_price)}
                      </td>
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
