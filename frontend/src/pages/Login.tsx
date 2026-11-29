import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { FeinLogo } from "../components/Logo";
import { Input, Label } from "../components/ui";
import { ThemeToggle } from "../lib/theme";

export default function Login() {
  const { login, register } = useAuth();
  const [params] = useSearchParams();
  const [mode, setMode] = useState<"login" | "register">(params.get("signup") ? "register" : "login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const isLogin = mode === "login";

  function switchMode() {
    setMode(isLogin ? "register" : "login");
    setErr(null);
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr(null);
    if (!isLogin && password.length < 10) {
      setErr("Password must be at least 10 characters.");
      return;
    }
    setBusy(true);
    try {
      if (isLogin) await login(email, password);
      else await register(email, password, name);
    } catch (e: any) {
      setErr(e.message ?? "Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="relative flex min-h-screen flex-col bg-surface">
      <ThemeToggle className="absolute top-4 right-4" />
      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <div className="w-full max-w-[400px]">
          <div className="rounded border border-line bg-card px-8 py-10">
            <Link to="/" aria-label="fien.si home" className="mx-auto block w-fit">
              <FeinLogo className="h-9 w-auto text-logo" />
            </Link>
            <h1 className="mt-5 text-center text-xl font-normal text-ink">
              {isLogin ? "Log in to fien.si" : "Create your fien.si account"}
            </h1>

            <form onSubmit={submit} className="mt-8 space-y-5" noValidate>
              {!isLogin && (
                <div>
                  <Label htmlFor="full-name">Full name</Label>
                  <Input
                    id="full-name"
                    autoComplete="name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                  />
                </div>
              )}

              <div>
                <Label htmlFor="email-address">Email</Label>
                <Input
                  id="email-address"
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>

              <div>
                <div className="flex items-center justify-between">
                  <Label htmlFor="account-password">Password</Label>
                  <button
                    type="button"
                    onClick={() => setShowPassword((s) => !s)}
                    className="mb-1.5 text-xs text-brand hover:text-ink"
                  >
                    {showPassword ? "Hide" : "Show"}
                  </button>
                </div>
                <Input
                  id="account-password"
                  type={showPassword ? "text" : "password"}
                  required
                  autoComplete={isLogin ? "current-password" : "new-password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                {!isLogin && <p className="mt-1.5 text-xs text-subtle">At least 10 characters.</p>}
              </div>

              {err && (
                <p role="alert" className="rounded-[3px] border border-loss/20 bg-loss-tint px-3 py-2 text-sm text-loss">
                  {err}
                </p>
              )}

              <button
                type="submit"
                disabled={busy}
                className="w-full rounded-[3px] bg-brand-solid py-2.5 text-[15px] font-medium text-white transition-colors hover:bg-brand-solid-hover disabled:opacity-60"
              >
                {busy ? (isLogin ? "Logging in…" : "Creating account…") : isLogin ? "Log in" : "Sign up"}
              </button>
            </form>

            {isLogin && (
              <button
                type="button"
                onClick={() => alert("Password reset is managed via identity administration or security policy.")}
                className="mx-auto mt-5 block text-sm text-muted hover:text-brand"
              >
                Forgot password?
              </button>
            )}
          </div>

          <p className="mt-6 text-center text-sm text-muted">
            {isLogin ? "Don't have an account? " : "Already have an account? "}
            <button type="button" onClick={switchMode} className="text-brand hover:text-ink">
              {isLogin ? "Sign up now" : "Log in"}
            </button>
          </p>
        </div>
      </main>

      <footer className="pb-6 text-center text-xs text-subtle">© 2026 fien.si</footer>
    </div>
  );
}
