import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { FeinLogo } from "../components/Logo";
import { useAuth } from "../lib/auth";

const FEATURES = [
  {
    title: "Advanced Charts",
    description: "Professional-grade candlestick charts with real-time data and multiple timeframes",
    icon: "M3 3v18h18M8 16v-5M12 16V8M16 16v-3",
  },
  {
    title: "Lightning Fast",
    description: "Execute trades in milliseconds with our optimized trading engine",
    icon: "M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z",
  },
  {
    title: "Bank-Grade Security",
    description: "Your investments are protected with military-grade encryption",
    icon: "M12 2.75l7.5 2.8v5.6c0 4.7-3.2 8.7-7.5 10.1-4.3-1.4-7.5-5.4-7.5-10.1v-5.6L12 2.75z",
  },
  {
    title: "Smart Portfolio",
    description: "AI-powered insights to optimize your investment strategy",
    icon: "M21 12a2.25 2.25 0 00-2.25-2.25H15a3 3 0 110-6h3.75A2.25 2.25 0 0121 6v12a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 18V6a2.25 2.25 0 012.25-2.25h9.75M15 12h.008",
  },
  {
    title: "SIP & Mutual Funds",
    description: "Systematic investment plans with curated mutual fund options",
    icon: "M2.25 18L9 11.25l4.306 4.307a11.95 11.95 0 015.814-5.519l2.74-1.22m0 0l-5.94-2.28m5.94 2.28l-2.28 5.941",
  },
  {
    title: "Expert Support",
    description: "24/7 dedicated support from our trading experts",
    icon: "M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z",
  },
];

export default function Landing() {
  const { user } = useAuth();
  const nav = useNavigate();

  // 3D Zoom-out intro states: "intro" -> "active"
  const [introStage, setIntroStage] = useState<"zooming" | "ready">("zooming");

  useEffect(() => {
    // 3D zoom out sequence completes in ~2.1s
    const timer = setTimeout(() => {
      setIntroStage("ready");
    }, 2100);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="relative min-h-screen bg-[#06070A] text-[#EEF0F4] overflow-hidden selection:bg-[#5EEAD4] selection:text-[#04211D]">
      {/* 3D ZOOM-OUT SPLASH INTRO OVERLAY */}
      {introStage === "zooming" && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-[#06070A] pointer-events-none">
          {/* Spatial 3D Perspective container */}
          <div className="intro-3d-zoom flex flex-col items-center justify-center text-center">
            <div className="relative mb-5 flex h-24 w-24 items-center justify-center rounded-3xl border border-[#1A1F29] bg-[#0D1016] shadow-[0_0_80px_rgba(94,234,212,0.3),0_0_0_1px_rgba(255,255,255,0.05)_inset]">
              <FeinLogo className="h-14 w-auto drop-shadow-[0_0_25px_rgba(94,234,212,0.6)]" />
            </div>
            <h1 className="text-5xl md:text-6xl font-extrabold tracking-[-0.04em] text-white">
              <span className="font-display">fien<span className="text-[#5EEAD4]">.si</span></span>
            </h1>
            <p className="mt-2 text-sm uppercase tracking-[0.25em] text-[#8C95A5]">
              Wealth OS & Trading Platform
            </p>
          </div>
        </div>
      )}

      {/* BACKGROUND GRAPHIC (Financial Coordinate Grid + Subdued Neon Glow) */}
      <div className="absolute inset-0 pointer-events-none">
        {/* Subtle grid */}
        <div
          className="absolute inset-0"
          style={{
            backgroundImage: `linear-gradient(to right, rgba(255, 255, 255, 0.02) 1px, transparent 1px),
                              linear-gradient(to bottom, rgba(255, 255, 255, 0.02) 1px, transparent 1px)`,
            backgroundSize: "60px 60px",
          }}
        />

        {/* Ambient radial glows */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 h-[600px] w-[600px] rounded-full bg-[#5EEAD4]/[0.035] blur-[140px]" />

        {/* Diagonal stylized market chart curve on the right */}
        <svg
          className="absolute right-0 top-1/4 h-[500px] w-[500px] opacity-15 stroke-[#5EEAD4]"
          viewBox="0 0 500 500"
          fill="none"
        >
          <path
            d="M -50 450 Q 150 400 250 250 T 550 50"
            strokeWidth="1.5"
            strokeDasharray="4 4"
          />
        </svg>
      </div>

      {/* TOP NAVIGATION BAR */}
      <header className="relative z-20 flex w-full items-center justify-between px-5 py-5 sm:px-8 lg:px-12 transition-all duration-700">
        <Link to="/" className="flex items-center gap-3.5" aria-label="fien.si home">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-[#1A1F29] bg-[#0D1016] shadow-[0_1px_3px_rgba(0,0,0,0.5)] sm:h-14 sm:w-14">
            <FeinLogo className="h-7 w-auto sm:h-8 drop-shadow-[0_0_10px_rgba(94,234,212,0.35)]" />
          </div>
          <span className="font-display text-3xl leading-none text-white sm:text-4xl">
            fien<span className="text-[#5EEAD4]">.si</span>
          </span>
        </Link>

        <div className="flex items-center gap-4">
          <Link
            to={user ? "/" : "/login"}
            className="text-[14px] font-medium text-[#8C95A5] transition hover:text-white"
          >
            Dashboard
          </Link>

          <Link
            to="/login"
            className="rounded-xl bg-[#5EEAD4] px-5 py-2.5 text-[14px] font-semibold text-[#04211D] shadow-[0_1px_2px_rgba(0,0,0,0.2)] transition hover:bg-[#8AF2E2] hover:shadow-[0_0_20px_rgba(94,234,212,0.35)] active:scale-[0.98]"
          >
            Get Started
          </Link>
        </div>
      </header>

      {/* HERO SECTION */}
      <main className="relative z-10 mx-auto flex max-w-4xl flex-col items-center justify-center px-4 pt-16 pb-24 text-center md:pt-24">
        {/* Main Headline */}
        <h1 className="text-6xl text-[#EEF0F4] sm:text-7xl md:text-8xl lg:text-9xl !leading-[0.95]">
          Trade Smarter <br />
          <span className="text-[#5EEAD4] drop-shadow-[0_0_35px_rgba(94,234,212,0.35)]">
            with Fien
          </span>
        </h1>

        {/* Subtitle */}
        <p className="mt-6 max-w-2xl text-base sm:text-lg leading-relaxed text-[#8C95A5]">
          Experience the future of investing with India&apos;s most advanced
          AI-powered brokerage platform.
        </p>

        {/* Call-to-Action Buttons */}
        <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
          <button
            onClick={() => nav("/login")}
            className="rounded-xl bg-[#5EEAD4] px-7 py-3.5 text-sm sm:text-base font-semibold text-[#04211D] shadow-[0_1px_2px_rgba(0,0,0,0.3)] transition-all hover:bg-[#8AF2E2] hover:shadow-[0_0_25px_rgba(94,234,212,0.45)] active:scale-[0.98]"
          >
            Start Trading Now
          </button>

          <button
            onClick={() => document.getElementById("features")?.scrollIntoView({ behavior: "smooth" })}
            className="rounded-xl border border-[#1A1F29] bg-[#0D1016] px-7 py-3.5 text-sm sm:text-base font-medium text-[#C9CED8] transition-all hover:border-[#2A3140] hover:bg-[#121721] active:scale-[0.98]"
          >
            Explore Features
          </button>
        </div>

        {/* Institutional Trust Bullets */}
        <div className="mt-16 flex flex-wrap items-center justify-center gap-8 text-xs sm:text-sm text-[#8C95A5]">
          <div className="flex items-center gap-2">
            <svg className="h-4 w-4 text-[#5EEAD4]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
            </svg>
            <span>Bank-Grade Security</span>
          </div>

          <div className="flex items-center gap-2">
            <svg className="h-4 w-4 text-[#5EEAD4]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z" />
            </svg>
            <span>Real-Time NSE/BSE Feeds</span>
          </div>

          <div className="flex items-center gap-2">
            <svg className="h-4 w-4 text-[#5EEAD4]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 19.128a9.38 9.38 0 002.625.372 9.337 9.337 0 004.121-.952 4.125 4.125 0 00-7.533-2.493M15 19.128v-.003c0-1.113-.285-2.16-.786-3.07M15 19.128v.106A12.318 12.318 0 018.624 21c-2.331 0-4.512-.645-6.374-1.766l-.001-.109a6.375 6.375 0 0111.964-3.07M12 6.375a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zm8.25 2.25a2.625 2.625 0 11-5.25 0 2.625 2.625 0 015.25 0z" />
            </svg>
            <span>Active Trading Community</span>
          </div>
        </div>

        {/* Scroll Indicator */}
        <div className="mt-16 text-[#5E6778]">
          <svg className="mx-auto h-5 w-5 animate-bounce text-[#5EEAD4]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 8.25l-7.5 7.5-7.5-7.5" />
          </svg>
        </div>
      </main>

      {/* FEATURES */}
      <section id="features" className="relative z-10 mx-auto max-w-6xl scroll-mt-8 px-6 py-24">
        <div className="text-center">
          <h2 className="font-display text-5xl text-[#EEF0F4] md:text-6xl">
            Powerful <span className="text-[#5EEAD4]">features</span>
          </h2>
          <p className="mt-4 text-lg text-[#8C95A5]">
            Everything you need to make informed investment decisions
          </p>
        </div>

        <div className="mt-14 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => (
            <div
              key={f.title}
              className="group rounded-[20px] border border-[#1A1F29] bg-[#0D1016] p-7 transition-colors duration-200 hover:border-[#2C9C8C]/60"
            >
              <div className="mb-6 flex h-11 w-11 items-center justify-center rounded-xl border border-[#1A1F29] bg-[#5EEAD4]/[0.06] text-[#5EEAD4]">
                <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.6} aria-hidden="true">
                  <path strokeLinecap="round" strokeLinejoin="round" d={f.icon} />
                </svg>
              </div>
              <h3 className="font-display text-[1.7rem] leading-tight text-[#EEF0F4]">{f.title}</h3>
              <p className="mt-3 text-[15px] leading-relaxed text-[#8C95A5]">{f.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CALL TO ACTION */}
      <section className="relative z-10 border-t border-[#1A1F29] px-6 py-28 text-center">
        <div className="pointer-events-none absolute inset-x-0 top-0 mx-auto h-64 max-w-3xl bg-[radial-gradient(50%_60%_at_50%_0%,rgba(94,234,212,0.08),transparent_70%)]" />
        <h2 className="relative font-display text-5xl text-[#EEF0F4] md:text-6xl">Ready to start trading?</h2>
        <p className="relative mx-auto mt-5 max-w-xl text-lg text-[#8C95A5]">
          Join thousands of investors who trust fien.si for their investment journey
        </p>
        <button
          onClick={() => nav("/login")}
          className="relative mt-10 rounded-xl bg-[#5EEAD4] px-8 py-3.5 text-base font-bold text-[#04211D] transition hover:bg-[#8AF2E2] hover:shadow-[0_0_25px_rgba(94,234,212,0.35)] active:scale-[0.98]"
        >
          Open your account
        </button>
        <div className="relative mt-8 inline-flex items-center gap-2.5 text-sm font-semibold text-[#D9C28F]">
          <svg width="18" height="20" viewBox="0 0 20 22" fill="none" aria-hidden="true">
            <path d="M10 1l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V4l8-3z" stroke="currentColor" strokeWidth="1.5" />
            <path d="M6.5 11l2.4 2.4L13.5 8.8" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Built for SEBI compliance
        </div>
      </section>

      {/* FOOTER */}
      <footer className="relative z-10 border-t border-[#1A1F29] px-6 py-8">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <FeinLogo className="h-6 w-auto" />
            <span className="font-display text-2xl text-[#EEF0F4]">
              fien<span className="text-[#5EEAD4]">.si</span>
            </span>
          </div>
          <p className="text-sm text-[#8C95A5]">© 2026 fien.si. All rights reserved. SEBI Registered.</p>
        </div>
      </footer>

      {/* Floating Action / Help widget button on bottom-right */}
      <div className="fixed bottom-6 right-6 z-30 flex flex-col items-center gap-2">
        <button
          onClick={() => nav("/login")}
          className="flex h-12 w-12 items-center justify-center rounded-full bg-[#5EEAD4] text-[#04211D] shadow-[0_4px_20px_rgba(94,234,212,0.4)] transition hover:scale-105 active:scale-95"
          aria-label="Contact / Assistant"
        >
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 01.865-.502 49.188 49.188 0 003.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z" />
          </svg>
        </button>
      </div>
    </div>
  );
}
