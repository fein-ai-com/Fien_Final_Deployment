import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError, BrokerConnection, BrokerFunds, BrokerOrder, LiveOrderResult, LiveOrderTicket } from "../lib/api";
import { Button, Card, Empty, Input, Label, Pill, inr } from "../components/ui";

// Real orders in the linked Zerodha account: delivery (CNC) equity, NSE/BSE,
// market or limit. Every order goes through a confirmation step and carries an
// idempotency key, so a double click or retry can never place it twice.

const STATUS_TONE: Record<string, string> = {
  COMPLETE: "green",
  OPEN: "blue",
  "TRIGGER PENDING": "blue",
  "AMO REQ RECEIVED": "blue",
  REJECTED: "red",
  CANCELLED: "slate",
};

const selectClass =
  "w-full rounded-[3px] border border-line-strong bg-card px-3 py-2.5 text-sm text-ink outline-none transition-colors focus:border-brand";

export default function LiveTrade({ connection }: { connection: BrokerConnection }) {
  const [exchange, setExchange] = useState<"NSE" | "BSE">("NSE");
  const [symbol, setSymbol] = useState("");
  const [side, setSide] = useState<"BUY" | "SELL">("BUY");
  const [qty, setQty] = useState(1);
  const [orderType, setOrderType] = useState<"MARKET" | "LIMIT">("LIMIT");
  const [price, setPrice] = useState(0);
  const [confirm, setConfirm] = useState<{ ticket: LiveOrderTicket; key: string } | null>(null);
  const [msg, setMsg] = useState<{ tone: "ok" | "warn" | "err"; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [funds, setFunds] = useState<BrokerFunds | null>(null);
  const [orders, setOrders] = useState<BrokerOrder[] | null>(null);
  const [loadErr, setLoadErr] = useState<string | null>(null);

  async function refresh() {
    try {
      const [f, o] = await Promise.all([
        api.get<BrokerFunds>("/broker/me/funds"),
        api.get<BrokerOrder[]>("/broker/orders"),
      ]);
      setFunds(f);
      setOrders(o);
      setLoadErr(null);
    } catch (e: any) {
      setLoadErr(e.message);
    }
  }

  useEffect(() => {
    refresh();
    const t = window.setInterval(refresh, 15000); // order statuses change as they fill
    return () => window.clearInterval(t);
  }, []);

  const isBuy = side === "BUY";
  const isLimit = orderType === "LIMIT";
  const value = isLimit ? qty * price : null;

  function review(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    const sym = symbol.trim().toUpperCase();
    if (!/^[A-Z0-9&-]{1,40}$/.test(sym)) return setMsg({ tone: "err", text: "Enter a valid trading symbol, eg: INFY." });
    if (!Number.isInteger(qty) || qty < 1) return setMsg({ tone: "err", text: "Quantity must be a whole number of at least 1." });
    if (isLimit && !(price > 0)) return setMsg({ tone: "err", text: "Enter a limit price above ₹0." });
    const ticket: LiveOrderTicket = { exchange, symbol: sym, side, quantity: qty, order_type: orderType };
    if (isLimit) ticket.price = price;
    // New key per reviewed order: confirming twice sends the same key, never a second order.
    setConfirm({ ticket, key: crypto.randomUUID() });
  }

  async function place() {
    if (!confirm) return;
    setBusy(true);
    try {
      const r = await api.post<LiveOrderResult>("/broker/orders", confirm.ticket, { "Idempotency-Key": confirm.key });
      const label = `${r.side === "BUY" ? "Buy" : "Sell"} ${r.quantity} ${r.symbol}`;
      if (r.status === "placed") setMsg({ tone: "ok", text: `${label} sent to Zerodha (order ${r.broker_order_id}). Its status is shown below.` });
      else if (r.status === "rejected") setMsg({ tone: "err", text: r.message ?? "Zerodha rejected the order." });
      else setMsg({ tone: "warn", text: r.message ?? "Order status unknown. Check your order book." });
      setConfirm(null);
      refresh();
    } catch (e: any) {
      const unconfirmed = e instanceof ApiError && e.code === "BROKER_ORDER_UNCONFIRMED";
      setMsg({ tone: unconfirmed ? "warn" : "err", text: e.message });
      setConfirm(null);
      refresh();
    } finally {
      setBusy(false);
    }
  }

  async function cancel(o: BrokerOrder) {
    if (!window.confirm(`Cancel your ${o.side?.toLowerCase()} order for ${o.quantity} ${o.symbol}?`)) return;
    try {
      await api.del(`/broker/orders/${o.order_id}`);
      setMsg({ tone: "ok", text: `Cancellation of order ${o.order_id} sent to Zerodha.` });
    } catch (e: any) {
      setMsg({ tone: "err", text: e.message });
    }
    refresh();
  }

  const msgClass = {
    ok: "border-gain/20 bg-gain-tint text-gain",
    warn: "border-warn/20 bg-warn-tint text-warn",
    err: "border-loss/20 bg-loss-tint text-loss",
  };

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      {/* Order window */}
      <Card flush>
        <div className={`px-5 py-4 text-white ${isBuy ? "bg-brand-solid" : "bg-loss"}`}>
          <div className="flex items-center justify-between">
            <span className="font-medium">{isBuy ? "Buy" : "Sell"} {symbol.toUpperCase() || "—"}</span>
            <div className="flex rounded-[3px] bg-white/20 p-0.5 text-xs" role="tablist" aria-label="Order side">
              {(["BUY", "SELL"] as const).map((s) => (
                <button
                  type="button"
                  role="tab"
                  aria-selected={side === s}
                  key={s}
                  onClick={() => { setSide(s); setConfirm(null); }}
                  className={`rounded-[2px] px-3 py-1 capitalize transition-colors ${side === s ? "bg-card text-ink" : "text-white"}`}
                >
                  {s.toLowerCase()}
                </button>
              ))}
            </div>
          </div>
          <p className="tabular mt-1 text-xs text-white/80">
            Zerodha {connection.external_account_id} · Cash {funds ? inr(funds.available_cash) : "…"}
          </p>
        </div>

        {confirm ? (
          <div className="space-y-4 p-5">
            <p className="text-sm text-ink">Please confirm this real order:</p>
            <dl className="tabular space-y-2 rounded-[3px] border border-line p-4 text-sm">
              {[
                ["Action", `${confirm.ticket.side === "BUY" ? "Buy" : "Sell"} (delivery)`],
                ["Instrument", `${confirm.ticket.symbol} · ${confirm.ticket.exchange}`],
                ["Quantity", String(confirm.ticket.quantity)],
                ["Price", confirm.ticket.order_type === "LIMIT" ? `Limit ${inr(confirm.ticket.price!)}` : "Market price"],
                ["Approx. value", confirm.ticket.order_type === "LIMIT" ? inr(confirm.ticket.quantity * confirm.ticket.price!) : "At market"],
              ].map(([k, v]) => (
                <div key={k} className="flex justify-between gap-4">
                  <dt className="text-subtle">{k}</dt>
                  <dd className="text-right text-ink">{v}</dd>
                </div>
              ))}
            </dl>
            <p className="rounded-[3px] border border-warn/20 bg-warn-tint px-3 py-2 text-xs text-warn">
              This sends a real order with real money to your Zerodha account {connection.external_account_id}. It can't
              be undone once it's filled.
            </p>
            <div className="grid grid-cols-2 gap-3">
              <Button type="button" variant="secondary" onClick={() => setConfirm(null)} disabled={busy}>
                Edit
              </Button>
              <Button type="button" variant={confirm.ticket.side === "BUY" ? "primary" : "sell"} onClick={place} disabled={busy}>
                {busy ? "Sending…" : `Confirm ${confirm.ticket.side === "BUY" ? "buy" : "sell"}`}
              </Button>
            </div>
          </div>
        ) : (
          <form onSubmit={review} className="space-y-4 p-5">
            <div className="grid grid-cols-3 gap-3">
              <div className="col-span-2">
                <Label htmlFor="live-sym">Symbol</Label>
                <Input id="live-sym" value={symbol} onChange={(e) => setSymbol(e.target.value.toUpperCase())} placeholder="eg: INFY" autoComplete="off" />
              </div>
              <div>
                <Label htmlFor="live-exch">Exchange</Label>
                <select id="live-exch" className={selectClass} value={exchange} onChange={(e) => setExchange(e.target.value as "NSE" | "BSE")}>
                  <option>NSE</option>
                  <option>BSE</option>
                </select>
              </div>
            </div>

            <div>
              <Label>Order type</Label>
              <div className="grid grid-cols-2 rounded-[3px] border border-line-strong" role="radiogroup" aria-label="Order type">
                {(["LIMIT", "MARKET"] as const).map((t, i) => (
                  <button
                    key={t}
                    type="button"
                    role="radio"
                    aria-checked={orderType === t}
                    onClick={() => setOrderType(t)}
                    className={`py-2 text-sm capitalize transition-colors ${i > 0 ? "border-l border-line-strong" : ""} ${
                      orderType === t ? "bg-brand-tint text-brand" : "text-muted hover:text-ink"
                    }`}
                  >
                    {t.toLowerCase()}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <Label htmlFor="live-qty">Qty.</Label>
                <Input id="live-qty" type="number" min={1} step={1} value={qty} onChange={(e) => setQty(Number(e.target.value))} />
              </div>
              <div>
                <Label htmlFor="live-price">{isLimit ? "Limit price (₹)" : "Price"}</Label>
                {isLimit ? (
                  <Input id="live-price" type="number" min={0.05} step={0.05} value={price || ""} onChange={(e) => setPrice(Number(e.target.value))} />
                ) : (
                  <Input id="live-price" value="Market" disabled />
                )}
              </div>
            </div>

            <div className="flex justify-between border-t border-line pt-3 text-sm">
              <span className="text-subtle">Order value</span>
              <span className="tabular text-ink">{value !== null ? inr(value) : "At market"}</span>
            </div>
            <p className="text-xs text-subtle">Delivery (CNC) · Day order · Markets open 9:15 AM – 3:30 PM IST, Mon–Fri.</p>

            {msg && (
              <p role="status" className={`rounded-[3px] border px-3 py-2 text-sm ${msgClass[msg.tone]}`}>
                {msg.text}
              </p>
            )}

            <Button type="submit" variant={isBuy ? "primary" : "sell"} className="w-full">
              Review {isBuy ? "buy" : "sell"} order
            </Button>
          </form>
        )}
      </Card>

      {/* Today's orders */}
      <Card flush className="lg:col-span-2">
        <div className="flex items-center justify-between border-b border-line px-5 py-3">
          <h2 className="text-base font-medium">Today's Zerodha orders{orders ? ` (${orders.length})` : ""}</h2>
          <button type="button" onClick={refresh} className="text-sm text-brand hover:text-ink">
            Refresh
          </button>
        </div>
        {loadErr ? (
          <Empty title="Couldn't load your Zerodha orders." hint={loadErr}>
            <Link to="/profile" className="mt-3 inline-block text-sm text-brand hover:text-ink">
              Check your Zerodha connection
            </Link>
          </Empty>
        ) : orders === null ? (
          <p className="py-12 text-center text-sm text-subtle">Loading orders…</p>
        ) : orders.length === 0 ? (
          <Empty title="No orders today." hint="Orders you place here or in Kite appear in this list." />
        ) : (
          <div className="overflow-x-auto">
            <table className="tabular w-full text-sm">
              <thead>
                <tr className="border-b border-line text-xs text-subtle">
                  <th className="hidden px-3 py-2.5 text-left font-normal sm:table-cell sm:px-5">Time</th>
                  <th className="px-3 py-2.5 sm:px-5 text-left font-normal">Instrument</th>
                  <th className="px-3 py-2.5 sm:px-5 text-right font-normal">Qty.</th>
                  <th className="px-3 py-2.5 sm:px-5 text-right font-normal">Price</th>
                  <th className="px-3 py-2.5 sm:px-5 text-left font-normal">Status</th>
                  <th className="hidden px-3 py-2.5 sm:table-cell sm:px-5" />
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {orders.map((o) => (
                  <tr key={o.order_id} className="hover:bg-surface">
                    <td className="hidden px-3 py-3 text-muted sm:table-cell sm:px-5">{o.placed_at?.slice(11, 16) ?? "—"}</td>
                    <td className="px-3 py-3 sm:px-5">
                      <span className={o.side === "BUY" ? "text-brand" : "text-loss"}>{o.side === "BUY" ? "Buy" : "Sell"}</span>{" "}
                      <span className="text-ink">{o.symbol}</span>
                      <span className="block text-xs text-subtle sm:ml-1 sm:inline">{o.exchange} · {o.product}</span>
                    </td>
                    <td className="px-3 py-3 sm:px-5 text-right text-ink">{o.filled_quantity}/{o.quantity}</td>
                    <td className="px-3 py-3 sm:px-5 text-right text-ink">
                      {o.average_price > 0 ? inr(o.average_price) : o.order_type === "MARKET" ? "Market" : inr(o.price)}
                    </td>
                    <td className="px-3 py-3 sm:px-5">
                      <Pill tone={STATUS_TONE[o.status ?? ""] ?? "default"}>{(o.status ?? "—").toLowerCase()}</Pill>
                      {o.status === "REJECTED" && o.status_message && (
                        <p className="mt-1 max-w-xs text-xs text-loss">{o.status_message}</p>
                      )}
                      {o.cancellable && (
                        <button type="button" onClick={() => cancel(o)} className="mt-1 block text-xs text-loss hover:underline sm:hidden">
                          Cancel
                        </button>
                      )}
                    </td>
                    <td className="hidden px-3 py-3 text-right sm:table-cell sm:px-5">
                      {o.cancellable && (
                        <button type="button" onClick={() => cancel(o)} className="text-xs text-loss hover:underline">
                          Cancel
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
