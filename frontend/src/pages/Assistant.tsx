import { useRef, useState } from "react";
import { api, ChatReply } from "../lib/api";
import { Button, Card, Input, PageHeader, Pill } from "../components/ui";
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
  escalated: "blue",
  error: "red",
};

const STATUS_LABEL: Record<string, string> = {
  allowed: "Sourced",
  caution: "General info",
  refused: "Declined",
  escalated: "Sent to support",
  error: "Error",
};

const SUGGESTIONS = ["What is an emergency fund?", "How does diversification reduce risk?", "What is a SIP?"];

export default function Assistant() {
  const [messages, setMessages] = useState<Msg[]>([
    {
      role: "ai",
      text: "Hi! Ask me about investing, markets or personal finance. I'll show the sources I use. I can't place trades or give personalised buy/sell advice.",
    },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  async function ask(text: string) {
    text = text.trim();
    if (!text || busy) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text }]);
    setBusy(true);
    try {
      const r = await api.post<ChatReply>("/ai/chat", { message: text });
      setMessages((m) => [...m, { role: "ai", text: r.response, status: r.status, citations: r.citations }]);
    } catch (e: any) {
      setMessages((m) => [
        ...m,
        { role: "ai", text: `Couldn't reach the assistant: ${e.message}. Please try again.`, status: "error" },
      ]);
    } finally {
      setBusy(false);
      setTimeout(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), 50);
    }
  }

  return (
    <div className="flex h-[calc(100vh-7.5rem)] flex-col gap-5">
      <PageHeader title="Assistant" subtitle="Educational answers with sources. Not investment advice." />

      <Card flush className="flex min-h-0 flex-1 flex-col">
        <div className="flex-1 space-y-5 overflow-y-auto px-5 py-5">
          {messages.map((m, i) =>
            m.role === "user" ? (
              <div key={i} className="flex justify-end">
                <p className="max-w-[75%] whitespace-pre-wrap rounded bg-brand-solid px-4 py-2.5 text-sm text-white">{m.text}</p>
              </div>
            ) : (
              <div key={i} className="flex gap-3">
                <span className="mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-full border border-line bg-card">
                  <FeinLogo className="h-4 w-auto text-logo" />
                </span>
                <div className="max-w-[80%] rounded border border-line bg-surface px-4 py-3 text-sm text-ink">
                  {m.status && (
                    <div className="mb-2">
                      <Pill tone={STATUS_TONE[m.status] ?? "slate"}>{STATUS_LABEL[m.status] ?? m.status}</Pill>
                    </div>
                  )}
                  <p className="whitespace-pre-wrap leading-relaxed">{m.text}</p>
                  {m.status === "caution" && (
                    <p className="mt-2 text-xs italic text-subtle">
                      General information. Not from fien.si's verified sources.
                    </p>
                  )}
                  {m.citations && m.citations.length > 0 && (
                    <div className="mt-3 border-t border-line pt-2.5">
                      <p className="mb-1.5 text-xs text-subtle">Sources</p>
                      <ol className="space-y-1 text-xs text-muted">
                        {m.citations.map((c, j) => (
                          <li key={j}>
                            [{j + 1}] {c.title} <span className="text-subtle">· {c.source}</span>
                          </li>
                        ))}
                      </ol>
                    </div>
                  )}
                </div>
              </div>
            ),
          )}
          {messages.length === 1 && (
            <div className="flex flex-wrap gap-2 pl-11">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => ask(s)}
                  className="rounded-[3px] border border-line-strong px-3 py-1.5 text-xs text-muted transition-colors hover:border-brand hover:text-brand"
                >
                  {s}
                </button>
              ))}
            </div>
          )}
          {busy && <p className="pl-11 text-xs text-subtle">Thinking…</p>}
          <div ref={endRef} />
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            ask(input);
          }}
          className="flex gap-2 border-t border-line p-4"
        >
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question"
            aria-label="Your question"
            className="flex-1"
          />
          <Button type="submit" disabled={busy || !input.trim()}>
            Send
          </Button>
        </form>
      </Card>
    </div>
  );
}
