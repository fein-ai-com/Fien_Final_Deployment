import { useState, useRef, useEffect } from "react";
import { useAuth } from "../lib/auth";
import { FeinLogo } from "../components/Logo";

export default function Login() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // 3D Card cursor interaction states
  const cardRef = useRef<HTMLDivElement>(null);
  const [cardTransform, setCardTransform] = useState("rotateX(0deg) rotateY(0deg)");
  const [isHovered, setIsHovered] = useState(false);
  const [ambientPos, setAmbientPos] = useState({ x: -500, y: -500, visible: false });

  // Track global subtle ambient beacon following cursor
  useEffect(() => {
    function handleGlobalMouseMove(e: MouseEvent) {
      setAmbientPos({ x: e.clientX, y: e.clientY, visible: true });
    }
    function handleGlobalMouseLeave() {
      setAmbientPos((prev) => ({ ...prev, visible: false }));
    }
    window.addEventListener("mousemove", handleGlobalMouseMove);
    window.addEventListener("mouseleave", handleGlobalMouseLeave);
    return () => {
      window.removeEventListener("mousemove", handleGlobalMouseMove);
      window.removeEventListener("mouseleave", handleGlobalMouseLeave);
    };
  }, []);

  // 3D tilt calculation relative to authentication card
  function handleCardMouseMove(e: React.MouseEvent<HTMLDivElement>) {
    if (!cardRef.current) return;
    const rect = cardRef.current.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // CSS variables for inner spotlight
    cardRef.current.style.setProperty("--mouse-x", `${x}px`);
    cardRef.current.style.setProperty("--mouse-y", `${y}px`);

    // Normalized coordinates (-1 to 1)
    const centerX = rect.width / 2;
    const centerY = rect.height / 2;
    const rotateY = ((x - centerX) / centerX) * 5.5; // Max 5.5deg rotation
    const rotateX = -((y - centerY) / centerY) * 5.5;

    setCardTransform(`rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg) scale3d(1.008, 1.008, 1.008)`);
  }

  function handleCardMouseLeave() {
    setIsHovered(false);
    setCardTransform("rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)");
  }

  function handleCardMouseEnter() {
    setIsHovered(true);
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr(null);
    setBusy(true);
    try {
      if (mode === "login") {
        await login(email, password);
      } else {
        await register(email, password, name);
      }
    } catch (e: any) {
      setErr(e.message ?? "Authentication failed. Please verify your credentials.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="fintech-bg relative flex min-h-screen flex-col items-center justify-between px-4 py-8 sm:px-6 lg:px-8 overflow-hidden">
      {/* 3D ambient cursor follower beacon */}
      {ambientPos.visible && (
        <div
          className="ambient-cursor-beacon"
          style={{
            left: `${ambientPos.x}px`,
            top: `${ambientPos.y}px`,
          }}
        />
      )}

      {/* Top spacing / layout anchor */}
      <div className="w-full max-w-[520px]" />

      {/* Main vertical authentication block with 3D perspective wrapper */}
      <div className="panel-rise fintech-perspective-container w-full max-w-[500px] my-auto relative z-10">
        {/* Brand Header */}
        <div className="mb-7 flex flex-col items-center text-center">
          <div className="relative mb-3 flex h-12 w-12 items-center justify-center rounded-xl border border-[#1A1F29] bg-[#0D1016] shadow-[0_1px_3px_rgba(0,0,0,0.5),0_0_0_1px_rgba(255,255,255,0.03)_inset]">
            <FeinLogo className="h-6 w-auto" />
          </div>

          <h1 className="text-2xl font-bold tracking-[-0.03em] text-[#EEF0F4] sm:text-[26px]">
            <span className="font-display">fien<span className="text-[#5EEAD4]">.si</span></span>
          </h1>
          <p className="mt-1 text-[13px] font-normal tracking-normal text-[#8C95A5]">
            Next-Gen Wealth OS & Trading Platform
          </p>
        </div>

        {/* Authentication Card with Interactive 3D Cursor Placement Tilt */}
        <div
          ref={cardRef}
          onMouseMove={handleCardMouseMove}
          onMouseEnter={handleCardMouseEnter}
          onMouseLeave={handleCardMouseLeave}
          style={{ transform: cardTransform }}
          className="fintech-card p-6 sm:p-8"
        >
          {/* Subtle cursor spotlight beam overlay */}
          <div
            className="card-cursor-spotlight"
            style={{ opacity: isHovered ? 1 : 0 }}
          />

          {/* Segmented Control Tabs */}
          <div
            role="tablist"
            aria-label="Authentication modes"
            className="relative mb-6 grid grid-cols-2 rounded-lg border border-[#1A1F29] bg-[#090B10] p-1 z-10"
          >
            {/* Sliding Tab Pill */}
            <div
              className={`absolute top-1 bottom-1 w-[calc(50%-4px)] rounded-md bg-[#5EEAD4] shadow-[0_1px_2px_rgba(0,0,0,0.25)] transition-all duration-200 ease-out ${
                mode === "login" ? "left-1" : "left-[calc(50%+2px)]"
              }`}
            />

            <button
              type="button"
              role="tab"
              aria-selected={mode === "login"}
              onClick={() => {
                setMode("login");
                setErr(null);
              }}
              className={`relative z-10 py-2 text-center text-[13px] font-semibold tracking-wide transition-colors duration-150 ${
                mode === "login"
                  ? "text-[#04211D]"
                  : "text-[#8C95A5] hover:text-[#C9CED8]"
              }`}
            >
              Sign In
            </button>

            <button
              type="button"
              role="tab"
              aria-selected={mode === "register"}
              onClick={() => {
                setMode("register");
                setErr(null);
              }}
              className={`relative z-10 py-2 text-center text-[13px] font-semibold tracking-wide transition-colors duration-150 ${
                mode === "register"
                  ? "text-[#04211D]"
                  : "text-[#8C95A5] hover:text-[#C9CED8]"
              }`}
            >
              Create Account
            </button>
          </div>

          {/* Form */}
          <form onSubmit={submit} className="space-y-4" noValidate>
            {mode === "register" && (
              <div className="space-y-1.5">
                <label
                  htmlFor="full-name"
                  className="block text-[12px] font-medium tracking-wide text-[#8C95A5]"
                >
                  Full name
                </label>
                <input
                  id="full-name"
                  type="text"
                  required
                  autoComplete="name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Eleanor Vance"
                  className="fintech-input h-[50px] w-full rounded-lg px-3.5 text-[14px] placeholder-[#5E6778]"
                />
              </div>
            )}

            <div className="space-y-1.5">
              <label
                htmlFor="email-address"
                className="block text-[12px] font-medium tracking-wide text-[#8C95A5]"
              >
                Institutional or personal email
              </label>
              <input
                id="email-address"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@domain.com"
                className="fintech-input h-[50px] w-full rounded-lg px-3.5 text-[14px] placeholder-[#5E6778]"
              />
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label
                  htmlFor="account-password"
                  className="block text-[12px] font-medium tracking-wide text-[#8C95A5]"
                >
                  Password
                </label>
                {mode === "login" && (
                  <button
                    type="button"
                    onClick={() => alert("Password reset is managed via identity administration or security policy.")}
                    className="text-[12px] font-medium text-[#8C95A5] transition-colors hover:text-[#5EEAD4] hover:underline"
                  >
                    Forgot password?
                  </button>
                )}
              </div>
              <div className="relative">
                <input
                  id="account-password"
                  type={showPassword ? "text" : "password"}
                  required
                  autoComplete={mode === "login" ? "current-password" : "new-password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={mode === "login" ? "••••••••••••" : "At least 10 characters"}
                  className="fintech-input h-[50px] w-full rounded-lg pl-3.5 pr-11 text-[14px] placeholder-[#5E6778]"
                />
                <button
                  type="button"
                  tabIndex={-1}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute inset-y-0 right-0 flex items-center pr-3.5 text-[#5E6778] transition-colors hover:text-[#8C95A5]"
                >
                  {showPassword ? (
                    /* Eye Slash Icon */
                    <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
                    </svg>
                  ) : (
                    /* Eye Icon */
                    <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
                      <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                  )}
                </button>
              </div>
            </div>

            {mode === "login" && (
              <div className="flex items-center pt-0.5">
                <label className="flex cursor-pointer items-center gap-2 select-none">
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                    className="fintech-checkbox"
                  />
                  <span className="text-[12px] font-normal text-[#8C95A5]">
                    Remember this terminal session
                  </span>
                </label>
              </div>
            )}

            {/* Error Message banner */}
            {err && (
              <div className="flex items-start gap-2.5 rounded-lg border border-[#4A2626] bg-[#1C1214] px-3.5 py-2.5 text-[12px] text-[#F2736B]">
                <svg className="h-4 w-4 shrink-0 text-[#F2736B]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
                </svg>
                <div className="flex-1 font-medium">{err}</div>
              </div>
            )}

            {/* Primary Action Button */}
            <div className="pt-2">
              <button
                type="submit"
                disabled={busy}
                className="group relative flex h-[50px] w-full items-center justify-center gap-2 rounded-lg bg-[#5EEAD4] px-4 text-[14px] font-semibold text-[#04211D] transition-all duration-150 hover:bg-[#8AF2E2] active:scale-[0.99] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#5EEAD4] focus-visible:ring-offset-2 focus-visible:ring-offset-[#0D1016] disabled:cursor-not-allowed disabled:opacity-60"
              >
                {busy ? (
                  <span className="flex items-center gap-2 text-[#04211D]">
                    <svg className="h-4 w-4 animate-spin text-[#04211D]" viewBox="0 0 24 24" fill="none">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    <span>Authenticating…</span>
                  </span>
                ) : (
                  <span>{mode === "login" ? "Sign In to Platform" : "Create Investment Account"}</span>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Security & Regulatory Trust Indicator */}
        <div className="mt-6 flex items-center justify-center gap-2 text-center text-[12px] text-[#5E6778]">
          <span className="inline-block h-1.5 w-1.5 rounded-full bg-[#5EEAD4]" />
          <svg className="h-3.5 w-3.5 text-[#8C95A5]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
          </svg>
          <span>Protected with bank-grade encryption · Argon2id authentication</span>
        </div>
      </div>

      {/* Footer System Status / Compliance line */}
      <footer className="w-full text-center text-[11px] text-[#4A5263]">
        © 2026 fien.si Technologies Ltd. All rights reserved. SEBI Compliant Broker Protocol.
      </footer>
    </div>
  );
}
