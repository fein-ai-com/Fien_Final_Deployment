import { useEffect, useState } from "react";
import { api, Notification } from "../lib/api";
import { Button, Card, Empty, PageHeader, Pill } from "../components/ui";

const CAT_TONE: Record<string, string> = {
  account: "blue",
  trade: "blue",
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
      <PageHeader
        title="Notifications"
        subtitle={unread ? `${unread} unread` : "You're all caught up."}
        action={unread > 0 && <Button variant="secondary" onClick={markAll}>Mark all as read</Button>}
      />

      <Card flush>
        {items.length === 0 ? (
          <Empty title="No notifications yet." hint="Account, trade and security updates will appear here." />
        ) : (
          <ul className="divide-y divide-line">
            {items.map((n) => (
              <li key={n.id}>
                <button
                  onClick={() => !n.read_at && markRead(n.id)}
                  disabled={!!n.read_at}
                  className={`flex w-full items-start gap-3 px-5 py-4 text-left transition-colors ${
                    n.read_at ? "cursor-default" : "hover:bg-surface"
                  }`}
                >
                  <span
                    className={`mt-2 h-2 w-2 shrink-0 rounded-full ${n.read_at ? "bg-transparent" : "bg-brand-solid"}`}
                    aria-label={n.read_at ? undefined : "Unread"}
                  />
                  <span className="flex-1">
                    <span className="flex flex-wrap items-center gap-2">
                      <span className={`text-sm ${n.read_at ? "text-muted" : "font-medium text-ink"}`}>{n.title}</span>
                      <Pill tone={CAT_TONE[n.category] ?? "slate"}>{n.category}</Pill>
                    </span>
                    <span className="mt-0.5 block text-sm text-muted">{n.body}</span>
                    <span className="mt-1 block text-xs text-subtle">{new Date(n.created_at).toLocaleString()}</span>
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
