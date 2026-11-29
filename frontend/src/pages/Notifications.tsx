import { useEffect, useState } from "react";
import { api, Notification } from "../lib/api";
import { Card, Pill } from "../components/ui";

const CAT_TONE: Record<string, string> = {
  account: "green",
  trade: "green",
  funds: "green",
  security: "red",
  marketing: "amber",
  system: "slate",
};

export default function Notifications() {
  const [items, setItems] = useState<Notification[]>([]);
  const [unread, setUnread] = useState(0);

  async function load() {
    setItems(await api.get<Notification[]>("/notifications/me"));
    setUnread((await api.get<{ unread: number }>("/notifications/me/unread-count")).unread);
  }
  useEffect(() => {
    load();
  }, []);

  async function markRead(id: string) {
    await api.post(`/notifications/me/read/${id}`);
    load();
  }
  async function markAll() {
    await api.post("/notifications/me/read-all");
    load();
  }

  return (
    <div className="space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-[#5EEAD4] shadow-[0_0_8px_#5EEAD4]" />
            <span className="text-xs font-semibold uppercase tracking-widest text-[#5EEAD4]">Activity Feed</span>
          </div>
          <h1 className="mt-1 text-4xl text-white">Notifications</h1>
          <p className="mt-0.5 text-xs text-[#8C95A5]">{unread} unread events awaiting review</p>
        </div>
        {unread > 0 && (
          <button
            onClick={markAll}
            className="rounded-xl border border-white/10 bg-[#0D1016] px-3.5 py-2 text-xs font-medium text-[#C9CED8] transition hover:border-[#5EEAD4]/40 hover:text-white"
          >
            Mark all as read
          </button>
        )}
      </header>

      <Card>
        {items.length === 0 ? (
          <div className="py-16 text-center text-sm text-[#8C95A5]">
            <p>No notifications yet.</p>
            <p className="mt-1 text-xs text-[#8C95A5]">
              System alerts, transaction receipts, and margin notices appear here.
            </p>
          </div>
        ) : (
          <ul className="divide-y divide-white/5">
            {items.map((n) => (
              <li
                key={n.id}
                onClick={() => !n.read_at && markRead(n.id)}
                className={`flex cursor-pointer items-start gap-3.5 py-3.5 transition px-2 rounded-xl ${
                  n.read_at ? "opacity-50" : "hover:bg-white/[0.03]"
                }`}
              >
                {!n.read_at && (
                  <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#5EEAD4] shadow-[0_0_6px_#5EEAD4]" />
                )}
                <div className={`flex-1 ${n.read_at ? "pl-5" : ""}`}>
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-white">{n.title}</span>
                    <Pill tone={CAT_TONE[n.category] ?? "slate"}>{n.category}</Pill>
                  </div>
                  <p className="mt-0.5 text-sm text-[#C9CED8]">{n.body}</p>
                  <p className="mt-1.5 text-[11px] text-[#8C95A5]">
                    {new Date(n.created_at).toLocaleString()}
                  </p>
                </div>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
