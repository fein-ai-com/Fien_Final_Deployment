import { useEffect, useState } from "react";
import { api, Notification } from "../lib/api";
import { Card, Pill } from "../components/ui";

const CAT_TONE: Record<string, string> = { account: "indigo", trade: "green", funds: "green", security: "red", marketing: "amber", system: "slate" };

export default function Notifications() {
  const [items, setItems] = useState<Notification[]>([]);
  const [unread, setUnread] = useState(0);

  async function load() {
    setItems(await api.get<Notification[]>("/notifications/me"));
    setUnread((await api.get<{ unread: number }>("/notifications/me/unread-count")).unread);
  }
  useEffect(() => { load(); }, []);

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
          <h1 className="text-2xl font-semibold text-white">Notifications</h1>
          <p className="mt-1 text-sm text-slate-400">{unread} unread</p>
        </div>
        {unread > 0 && <button onClick={markAll} className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-400 hover:text-slate-200">Mark all read</button>}
      </header>

      <Card>
        {items.length === 0 ? (
          <p className="py-12 text-center text-sm text-slate-500">No notifications yet. They appear here as you use the app.</p>
        ) : (
          <ul className="divide-y divide-slate-800/70">
            {items.map((n) => (
              <li key={n.id} onClick={() => !n.read_at && markRead(n.id)}
                className={`flex cursor-pointer items-start gap-3 py-3 transition ${n.read_at ? "opacity-60" : "hover:bg-slate-800/30"}`}>
                {!n.read_at && <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-indigo-400" />}
                <div className={`flex-1 ${n.read_at ? "pl-5" : ""}`}>
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-slate-100">{n.title}</span>
                    <Pill tone={CAT_TONE[n.category]}>{n.category}</Pill>
                  </div>
                  <p className="mt-0.5 text-sm text-slate-400">{n.body}</p>
                  <p className="mt-1 text-[11px] text-slate-600">{new Date(n.created_at).toLocaleString()}</p>
                </div>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
