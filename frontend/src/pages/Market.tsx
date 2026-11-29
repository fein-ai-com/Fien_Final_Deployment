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
      api
        .get<Instrument[]>(`/market/instruments?q=${encodeURIComponent(q)}`)
        .then(setResults)
        .catch(() => setResults([]));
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
        <div className="flex items-center gap-2">
          <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
          <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">NSE / BSE Feeds</span>
        </div>
        <h1 className="mt-1 text-4xl text-white">Market Radar</h1>
        <p className="mt-0.5 text-xs text-[#8C95A5]">Search securities and stream live tick quotes.</p>
      </header>

      <Input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Search ticker symbol or company name (e.g. TCS, INFY, RELIANCE)…"
        className="text-sm py-3"
      />

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-white">Discovered Instruments</h2>
            <Pill tone="green">{results.length} Matches</Pill>
          </div>

          {results.length === 0 ? (
            <div className="py-12 text-center text-sm text-[#8C95A5]">
              <p>No securities found for this query.</p>
              <p className="mt-1 text-xs text-[#8C95A5]">
                Type in the search field above to filter available instruments.
              </p>
            </div>
          ) : (
            <ul className="divide-y divide-white/5">
              {results.map((r) => (
                <li key={r.id}>
                  <button
                    onClick={() => pick(r.symbol)}
                    className="flex w-full items-center justify-between py-3 text-left transition hover:bg-white/[0.03] px-2 rounded-lg"
                  >
                    <div>
                      <span className="font-bold text-white tracking-wide">{r.symbol}</span>
                      <span className="ml-2.5 text-xs text-[#8C95A5]">{r.name}</span>
                    </div>
                    <Pill tone="indigo">{r.exchange}</Pill>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </Card>

        {/* Selected Quote Card */}
        <Card>
          <h2 className="mb-4 text-sm font-bold uppercase tracking-wider text-white">Live Quote Analysis</h2>
          {quote ? (
            <div className="space-y-4">
              <div className="flex items-baseline justify-between">
                <div>
                  <h3 className="text-3xl font-extrabold tracking-tight text-white">{quote.symbol}</h3>
                  <p className="text-xs text-[#8C95A5]">Market Price</p>
                </div>
                <div className="text-right">
                  <p className="text-3xl font-extrabold tracking-tight text-[#5EEAD4] drop-shadow-[0_0_12px_rgba(94,234,212,0.4)]">
                    {inr(quote.price)}
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3 pt-3 border-t border-white/10 text-xs">
                <div className="rounded-xl bg-[#06070A] p-3 border border-white/5">
                  <p className="text-[#8C95A5] uppercase tracking-wider font-semibold">Feed Source</p>
                  <p className="mt-1 font-bold text-[#C9CED8]">{quote.source}</p>
                </div>
                <div className="rounded-xl bg-[#06070A] p-3 border border-white/5">
                  <p className="text-[#8C95A5] uppercase tracking-wider font-semibold">As of</p>
                  <p className="mt-1 font-medium text-[#C9CED8]">
                    {new Date(quote.as_of).toLocaleTimeString()}
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <div className="py-12 text-center text-sm text-[#8C95A5]">
              {err ? (
                <p className="text-[#F2736B]">{err}</p>
              ) : (
                <p>Select any instrument on the left to inspect its live quote details.</p>
              )}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
