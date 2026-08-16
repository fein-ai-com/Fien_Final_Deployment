import { NavLink, useNavigate } from "react-router-dom";
import { ReactNode } from "react";
import { useAuth } from "../lib/auth";

const NAV = [
  { to: "/", label: "Dashboard", icon: "▦" },
  { to: "/market", label: "Market", icon: "📈" },
  { to: "/trade", label: "Demo Trade", icon: "⇄" },
  { to: "/assistant", label: "AI Assistant", icon: "✦" },
  { to: "/health", label: "Financial Health", icon: "❤" },
  { to: "/notifications", label: "Notifications", icon: "🔔" },
  { to: "/profile", label: "Profile", icon: "☰" },
];

export default function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const nav = useNavigate();

  return (
    <div className="app-bg min-h-screen">
      <div className="mx-auto flex max-w-7xl gap-6 px-4 py-6">
        {/* Sidebar */}
        <aside className="sticky top-6 hidden h-[calc(100vh-3rem)] w-60 shrink-0 flex-col rounded-2xl border border-slate-800/80 bg-slate-900/40 p-4 md:flex">
          <div className="mb-8 flex items-center gap-2 px-2">
            <div className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 font-bold text-white">F</div>
            <div>
              <p className="text-sm font-semibold text-white">FeinAI</p>
              <p className="text-[10px] uppercase tracking-widest text-slate-500">Wealth OS</p>
            </div>
          </div>

          <nav className="flex flex-1 flex-col gap-1">
            {NAV.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                end={n.to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition ${
                    isActive ? "bg-indigo-500/15 text-white" : "text-slate-400 hover:bg-slate-800/50 hover:text-slate-200"
                  }`
                }
              >
                <span className="w-5 text-center">{n.icon}</span>
                {n.label}
              </NavLink>
            ))}
          </nav>

          <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/50 p-3">
            <p className="truncate text-sm text-slate-200">{user?.full_name || user?.email}</p>
            <p className="text-[11px] uppercase tracking-wide text-slate-500">{user?.role}</p>
            <button
              onClick={() => { logout(); nav("/login"); }}
              className="mt-2 w-full rounded-lg border border-slate-700 px-2 py-1.5 text-xs text-slate-400 transition hover:border-rose-500/50 hover:text-rose-400"
            >
              Sign out
            </button>
          </div>
        </aside>

        {/* Content */}
        <main className="min-w-0 flex-1">{children}</main>
      </div>
    </div>
  );
}
