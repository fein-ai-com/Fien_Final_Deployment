import { useEffect, useState } from "react";
import { api, Instrument, Quote } from "../lib/api";
import { Card, CardHeader, Empty, Input, PageHeader, Pill, inr } from "../components/ui";

export default function Market() {
  const [q, setQ] = useState("");
  const [results, setResults] = useState<Instrument[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [quote, setQuote] = useState<Quote | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const t = setTimeout(() => {
      api
        .get<Instrument[]>(`/market/instruments?q=${encodeURIComponent(q)}`)
        .then(setResults)
        .catch(() => setResults([]));
    }, 250);
    return () => clearTimeout(t);
  }, [q]);

  async function pick(sym: string) {
    setSelected(sym);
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
      <PageHeader title="Market" subtitle="Search instruments and view their latest quote." />

      <Input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Search eg: TCS, INFY, RELIANCE"
        aria-label="Search instruments"
        className="py-3"
      />

      <div className="grid gap-6 md:grid-cols-5">
        <Card flush className="md:col-span-3">
          <div className="flex items-center justify-between border-b border-line px-5 py-3">
            <h2 className="text-base font-medium">Instruments</h2>
            <span className="text-xs text-subtle">{results.length} results</span>
          </div>
          {results.length === 0 ? (
            <Empty title="No instruments found." hint="Try a different symbol or company name." />
          ) : (
            <ul className="divide-y divide-line">
              {results.map((r) => (
                <li key={r.id}>
                  <button
                    onClick={() => pick(r.symbol)}
                    className={`flex w-full items-center justify-between px-5 py-3 text-left transition-colors hover:bg-surface ${
                      selected === r.symbol ? "bg-brand-tint" : ""
                    }`}
                  >
                    <span>
                      <span className="text-sm font-medium text-ink">{r.symbol}</span>
                      <span className="ml-3 text-xs text-subtle">{r.name}</span>
                    </span>
                    <span className="text-[11px] text-subtle">{r.exchange}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card className="md:col-span-2">
          <CardHeader title="Quote" />
          {quote ? (
            <div>
              <div className="flex items-baseline justify-between">
                <h3 className="text-lg font-medium">{quote.symbol}</h3>
                {quote.delayed && <Pill tone="amber">Delayed</Pill>}
              </div>
              <p className="tabular mt-2 text-4xl font-light text-ink-strong">{inr(quote.price)}</p>
              <dl className="mt-6 divide-y divide-line border-t border-line text-sm">
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">Source</dt>
                  <dd className="text-ink">{quote.source}</dd>
                </div>
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">As of</dt>
                  <dd className="tabular text-ink">{new Date(quote.as_of).toLocaleString()}</dd>
                </div>
                <div className="flex justify-between py-2.5">
                  <dt className="text-subtle">Currency</dt>
                  <dd className="text-ink">{quote.currency}</dd>
                </div>
              </dl>
            </div>
          ) : err ? (
            <p className="py-10 text-center text-sm text-loss">{err}</p>
          ) : (
            <Empty title="Select an instrument" hint="Its latest price, source and timestamp will appear here." />
          )}
        </Card>
      </div>
    </div>
  );
}
