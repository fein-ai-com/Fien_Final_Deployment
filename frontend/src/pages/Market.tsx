import { useEffect, useState } from "react";
import { api, Instrument, Quote } from "../lib/api";
import { Card, Input, Pill, inr } from "../components/ui";

export default function Market() {
  const [q, setQ] = useState("");
  const [results, setResults] = useState<Instrument[]>([]);
  const [quote, setQuote] = useState<Quote | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const t = setTimeout(() => {
      api.get<Instrument[]>(`/market/instruments?q=${encodeURIComponent(q)}`)
        .then(setResults).catch(() => setResults([]));
    }, 250);
    return () => clearTimeout(t);
  }, [q]);

  async function pick(sym: string) {
    setErr(null);
    setQuote(null);
    try {
      setQuote(await api.get<Quote>(`/market/quotes/${sym}`));
    } catch (e: any) {
      setErr(e.message);
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-white">Market</h1>
        <p className="mt-1 text-sm text-slate-400">Search instruments and view live-cached quotes.</p>
      </header>

      <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search by symbol or name (e.g. TCS)…" />

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="mb-3 text-sm font-semibold text-slate-200">Instruments</h2>
          {results.length === 0 ? (
            <p className="py-6 text-center text-sm text-slate-500">
              No instruments found. An admin/service token seeds them via
              <code className="mx-1 rounded bg-slate-800 px-1">PUT /api/v1/admin/market/instruments</code>.
            </p>
          ) : (
            <ul className="divide-y divide-slate-800/70">
              {results.map((r) => (
                <li key={r.id}>
                  <button onClick={() => pick(r.symbol)} className="flex w-full items-center justify-between py-2.5 text-left transition hover:opacity-80">
                    <span>
                      <span className="font-medium text-slate-100">{r.symbol}</span>
                      <span className="ml-2 text-sm text-slate-400">{r.name}</span>
                    </span>
                    <Pill>{r.exchange}</Pill>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card>
          <h2 className="mb-3 text-sm font-semibold text-slate-200">Quote</h2>
          {err && <p className="rounded-lg bg-rose-500/10 px-3 py-2 text-sm text-rose-400">{err}</p>}
          {quote ? (
            <div>
              <div className="flex items-baseline justify-between">
                <span className="text-lg font-semibold text-white">{quote.symbol}</span>
                <span className="text-2xl font-semibold text-emerald-400">{inr(quote.price)}</span>
              </div>
              <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-400">
                <Pill>source: {quote.source}</Pill>
                {quote.delayed && <Pill tone="amber">delayed</Pill>}
                <Pill>as of {new Date(quote.as_of).toLocaleString()}</Pill>
              </div>
            </div>
          ) : (
            !err && <p className="py-6 text-center text-sm text-slate-500">Select an instrument to see its quote.</p>
          )}
        </Card>
      </div>
    </div>
  );
}
