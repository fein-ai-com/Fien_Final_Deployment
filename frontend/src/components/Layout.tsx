import { Link, NavLink, useNavigate } from "react-router-dom";
import { ReactNode, useEffect, useRef, useState } from "react";
import { useAuth } from "../lib/auth";
import { FeinWordmark } from "./Logo";
import { ThemeToggle } from "../lib/theme";

const NAV = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/market", label: "Market" },
  { to: "/trade", label: "Demo trade" },
  { to: "/assistant", label: "Assistant" },
  { to: "/health", label: "Health" },
  { to: "/notifications", label: "Notifications" },
];

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `whitespace-nowrap px-3 py-2 text-sm transition-colors ${
    isActive ? "text-brand" : "text-muted hover:text-brand"
  }`;

export default function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  // Close the account menu on outside click.
  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, [open]);

  const name = user?.full_name || user?.email || "Account";

  return (
    <div className="min-h-screen bg-page">
      <header className="sticky top-0 z-20 border-b border-line bg-card">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-4 px-4 sm:px-6 md:h-14 md:flex-nowrap">
          <Link to="/dashboard" aria-label="fien.si dashboard" className="flex h-14 shrink-0 items-center">
            <FeinWordmark />
          </Link>

          {/* Phones: links wrap to their own scrollable row under the logo. */}
          <nav
            className="order-last -mx-4 flex w-[calc(100%+2rem)] items-center overflow-x-auto border-t border-line px-2 md:order-none md:mx-0 md:ml-auto md:w-auto md:border-0 md:px-0"
            aria-label="Main"
          >
            {NAV.map((n) => (
              <NavLink key={n.to} to={n.to} className={linkClass}>
                {n.label}
              </NavLink>
            ))}
          </nav>

          <ThemeToggle className="ml-auto shrink-0 md:ml-0" />

          <div className="relative shrink-0 md:border-l md:border-line md:pl-4" ref={menuRef}>
            <button
              onClick={() => setOpen((o) => !o)}
              aria-haspopup="menu"
              aria-expanded={open}
              className="flex items-center gap-2 text-sm text-muted hover:text-brand"
            >
              <span className="grid h-7 w-7 place-items-center rounded-full bg-brand-tint text-xs font-medium text-brand">
                {name[0].toUpperCase()}
              </span>
              <span className="hidden max-w-[10rem] truncate md:inline">{name}</span>
            </button>

            {open && (
              <div
                role="menu"
                className="absolute right-0 mt-2 w-56 rounded border border-line bg-card py-1 shadow-[var(--menu-shadow)]"
              >
                <div className="border-b border-line px-4 py-3">
                  <p className="truncate text-sm text-ink">{name}</p>
                  <p className="truncate text-xs text-subtle">{user?.email}</p>
                </div>
                <Link
                  role="menuitem"
                  to="/profile"
                  onClick={() => setOpen(false)}
                  className="block px-4 py-2 text-sm text-ink hover:bg-surface"
                >
                  Profile & settings
                </Link>
                <button
                  role="menuitem"
                  onClick={() => {
                    logout();
                    nav("/login");
                  }}
                  className="block w-full px-4 py-2 text-left text-sm text-ink hover:bg-surface"
                >
                  Log out
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">{children}</main>
    </div>
  );
}
