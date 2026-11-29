import { NavLink, useNavigate } from "react-router-dom";
import { ReactNode } from "react";
import { useAuth } from "../lib/auth";
import { FeinLogo } from "./Logo";

const NAV = [
  { to: "/dashboard", label: "Dashboard", icon: "▦" },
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
    <div className="app-bg min-h-screen text-[#EEF0F4]">
      {/* Top bar for mobile / ambient header */}
      <div className="mx-auto flex max-w-7xl gap-6 px-4 py-6">
        {/* Sidebar */}
        <aside className="sticky top-6 hidden h-[calc(100vh-3rem)] w-64 shrink-0 flex-col rounded-2xl border border-white/10 bg-[#0D1016]/80 backdrop-blur-xl p-5 md:flex shadow-2xl shadow-black/60">
          {/* Logo & Brand Header */}
          <div className="mb-8 flex items-center gap-3 px-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#121721] border border-white/10 shadow-inner">
              <FeinLogo className="h-6 w-auto drop-shadow-[0_0_8px_rgba(94,234,212,0.5)]" />
            </div>
            <div>
              <p className="text-base font-bold tracking-tight text-white flex items-center">
                <span className="font-display">fien<span className="text-[#5EEAD4]">.si</span></span>
              </p>
              <p className="text-[10px] font-medium tracking-widest text-[#8C95A5] uppercase">
                Next-Gen Trading
              </p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="flex flex-1 flex-col gap-1.5">
            {NAV.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                end={n.to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-3.5 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all duration-200 ${
                    isActive
                      ? "bg-[#5EEAD4]/15 text-[#5EEAD4] border border-[#5EEAD4]/30 shadow-[0_0_12px_rgba(94,234,212,0.12)]"
                      : "text-[#8C95A5] hover:bg-white/5 hover:text-white"
                  }`
                }
              >
                <span className="w-5 text-center text-base">{n.icon}</span>
                {n.label}
              </NavLink>
            ))}
          </nav>

          {/* User profile card */}
          <div className="mt-4 rounded-xl border border-white/10 bg-[#090B10]/80 p-3.5">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-[#5EEAD4]/20 text-xs font-bold text-[#5EEAD4] border border-[#5EEAD4]/30">
                {(user?.full_name || user?.email || "U")[0].toUpperCase()}
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-white">{user?.full_name || user?.email}</p>
                <p className="text-[10px] font-semibold tracking-wider uppercase text-[#5EEAD4]">{user?.role || "Trader"}</p>
              </div>
            </div>
            <button
              onClick={() => {
                logout();
                nav("/login");
              }}
              className="mt-3 w-full rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1.5 text-xs font-medium text-[#8C95A5] transition hover:border-[#F2736B]/40 hover:bg-[#F2736B]/10 hover:text-[#F2736B]"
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
