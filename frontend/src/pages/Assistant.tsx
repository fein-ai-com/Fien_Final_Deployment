import { useRef, useState } from "react";
import { api, ChatReply } from "../lib/api";
import { Button, Card, Input, Pill } from "../components/ui";
import { FeinLogo } from "../components/Logo";

interface Msg {
  role: "user" | "ai";
  text: string;
  status?: string;
  citations?: { title: string; source: string }[];
}

const STATUS_TONE: Record<string, string> = {
  allowed: "green",
  caution: "amber",
  refused: "red",
  escalated: "indigo",
};

export default function Assistant() {
  const [messages, setMessages] = useState<Msg[]>([
    {
      role: "ai",
      text: "Hello! I am your fien.si investment intelligence assistant. I analyze portfolio dynamics, Indian markets, and risk management with deterministic safety guardrails. What would you like to explore today?",
      status: "allowed",
    },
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
      <header className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
            <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">Guardrailed LLM Brain</span>
          </div>
          <h1 className="mt-1 text-4xl text-white">AI Assistant</h1>
          <p className="mt-0.5 text-xs text-[#8C95A5]">
            Strict compliance boundaries with source citations.
          </p>
        </div>
      </header>

      <Card className="flex min-h-0 flex-1 flex-col p-4">
        {/* Messages feed */}
        <div className="flex-1 space-y-4 overflow-y-auto pr-2">
          {messages.map((m, i) => (
            <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              {m.role === "ai" && (
                <div className="mr-2.5 mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-[#121721] border border-white/10">
                  <FeinLogo className="h-4 w-auto" />
                </div>
              )}
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  m.role === "user"
                    ? "bg-[#5EEAD4] text-[#04211D] font-medium shadow-[0_0_15px_rgba(94,234,212,0.2)]"
                    : "border border-white/10 bg-[#0D1016]/90 text-[#C9CED8]"
                }`}
              >
                {m.role === "ai" && m.status && (
                  <div className="mb-2">
                    <Pill tone={STATUS_TONE[m.status] ?? "slate"}>Status: {m.status}</Pill>
                  </div>
                )}
                <p className="whitespace-pre-wrap">{m.text}</p>
                {m.citations && m.citations.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1.5 border-t border-white/10 pt-2.5">
                    {m.citations.map((c, j) => (
                      <Pill key={j} tone="default">
                        📎 {c.title} · {c.source}
                      </Pill>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          {busy && (
            <div className="flex items-center gap-2 text-xs text-[#5EEAD4]">
              <span className="h-2 w-2 animate-ping rounded-full bg-[#5EEAD4]" />
              Synthesizing guarded market intelligence…
            </div>
          )}
          <div ref={endRef} />
        </div>

        {/* Input box */}
        <form onSubmit={send} className="mt-4 flex gap-2 border-t border-white/10 pt-3">
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about risk models, stock metrics, or wealth strategies…"
            className="flex-1"
          />
          <Button type="submit" disabled={busy || !input.trim()}>
            Send Prompt
          </Button>
        </form>
      </Card>
    </div>
  );
}
