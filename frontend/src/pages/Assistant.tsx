import { useRef, useState } from "react";
import { api, ChatReply } from "../lib/api";
import { Button, Card, Input, Pill } from "../components/ui";

interface Msg { role: "user" | "ai"; text: string; status?: string; citations?: { title: string; source: string }[]; }

const STATUS_TONE: Record<string, string> = { allowed: "green", caution: "amber", refused: "red", escalated: "indigo" };

export default function Assistant() {
  const [messages, setMessages] = useState<Msg[]>([
    { role: "ai", text: "Hi! I can explain investing and risk in plain language, grounded in verified sources. Ask me anything.", status: "allowed" },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  async function send(e: React.FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text }]);
    setBusy(true);
    try {
      const r = await api.post<ChatReply>("/ai/chat", { message: text });
      setMessages((m) => [...m, { role: "ai", text: r.response, status: r.status, citations: r.citations }]);
    } catch (e: any) {
      setMessages((m) => [...m, { role: "ai", text: e.message, status: "refused" }]);
    } finally {
      setBusy(false);
      setTimeout(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), 50);
    }
  }

  return (
    <div className="flex h-[calc(100vh-3rem)] flex-col space-y-4">
      <header>
        <h1 className="text-2xl font-semibold text-white">AI Assistant</h1>
        <p className="mt-1 text-sm text-slate-400">Guard-railed, cites its sources, never places orders.</p>
      </header>

      <Card className="flex min-h-0 flex-1 flex-col">
        <div className="flex-1 space-y-4 overflow-y-auto pr-1">
          {messages.map((m, i) => (
            <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm ${
                m.role === "user" ? "bg-gradient-to-r from-indigo-500 to-violet-500 text-white" : "bg-slate-800/70 text-slate-200"
              }`}>
                {m.role === "ai" && m.status && (
                  <div className="mb-1.5"><Pill tone={STATUS_TONE[m.status]}>{m.status}</Pill></div>
                )}
                <p className="whitespace-pre-wrap leading-relaxed">{m.text}</p>
                {m.citations && m.citations.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1.5 border-t border-slate-700/60 pt-2">
                    {m.citations.map((c, j) => <Pill key={j}>📎 {c.title} · {c.source}</Pill>)}
                  </div>
                )}
              </div>
            </div>
          ))}
          {busy && <p className="text-sm text-slate-500">Thinking…</p>}
          <div ref={endRef} />
        </div>

        <form onSubmit={send} className="mt-4 flex gap-2">
          <Input value={input} onChange={(e) => setInput(e.target.value)} placeholder="e.g. Explain diversification and risk" />
          <Button type="submit" disabled={busy}>Send</Button>
        </form>
      </Card>
    </div>
  );
}
