import { Link } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { FeinLogo, FeinWordmark } from "../components/Logo";
import { ThemeToggle } from "../lib/theme";

/* ------------------------------------------------------------------ */
/* Illustrations (original, flat: blue accent + greys, no gradients)  */
/* ------------------------------------------------------------------ */

function HeroArt() {
  return (
    <svg viewBox="0 0 720 360" className="mx-auto w-full max-w-3xl" role="img" aria-label="fien.si dashboard with a rising portfolio chart">
      <rect x="60" y="20" width="600" height="320" rx="8" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="60" y="20" width="600" height="40" rx="8" fill="var(--surface)" />
      <rect x="60" y="52" width="600" height="8" fill="var(--surface)" />
      {[0, 1, 2].map((i) => <circle key={i} cx={84 + i * 18} cy="40" r="5" fill="var(--line-strong)" />)}
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <rect x={90 + i * 150} y="84" width="70" height="8" rx="4" fill="var(--skel-2)" />
          <rect x={90 + i * 150} y="102" width="110" height="16" rx="4" fill={i === 1 ? "var(--tint-green)" : "var(--tint-blue)"} />
        </g>
      ))}
      <g stroke="var(--line)">
        {[0, 1, 2, 3].map((i) => <line key={i} x1="90" x2="630" y1={160 + i * 40} y2={160 + i * 40} />)}
      </g>
      <path d="M90 280 L160 262 L230 270 L300 230 L370 238 L440 196 L510 205 L580 168 L630 150 L630 300 L90 300 Z" fill="var(--brand)" opacity="0.08" />
      <path d="M90 280 L160 262 L230 270 L300 230 L370 238 L440 196 L510 205 L580 168 L630 150" fill="none" stroke="var(--brand)" strokeWidth="3" strokeLinejoin="round" />
      <circle cx="630" cy="150" r="5" fill="var(--brand)" />
      <rect x="0" y="120" width="150" height="150" rx="8" fill="var(--card)" stroke="var(--line-strong)" />
      {[0, 1, 2, 3].map((i) => (
        <g key={i}>
          <rect x="16" y={140 + i * 32} width="50" height="8" rx="4" fill="var(--skel)" />
          <rect x="96" y={140 + i * 32} width="38" height="8" rx="4" fill={i % 2 ? "var(--tint-red)" : "var(--tint-green)"} />
        </g>
      ))}
    </svg>
  );
}

/** Hub-and-spoke picture of the fien.si tools around one account. */
function EcosystemArt() {
  const nodes = [
    { x: 300, y: 60, label: "Demo trade" },
    { x: 500, y: 150, label: "Market" },
    { x: 470, y: 330, label: "Assistant" },
    { x: 130, y: 330, label: "Health score" },
    { x: 100, y: 150, label: "Broker link" },
  ];
  return (
    <svg viewBox="0 0 600 420" className="w-full" role="img" aria-label="One fien.si account connecting demo trading, market quotes, the assistant, health score and broker link">
      <circle cx="300" cy="210" r="175" fill="none" stroke="var(--line)" strokeDasharray="4 6" />
      {nodes.map((n) => <line key={n.label} x1="300" y1="210" x2={n.x} y2={n.y} stroke="var(--tint-blue)" strokeWidth="2" />)}
      <circle cx="300" cy="210" r="56" fill="var(--card)" stroke="var(--brand)" strokeWidth="2" />
      <FeinLogo x={274} y={176} width={52} height={40} className="text-logo" />
      <text x="300" y="248" textAnchor="middle" fontSize="13" fill="var(--ink)" fontFamily="Inter, sans-serif">Your account</text>
      {nodes.map((n) => (
        <g key={n.label}>
          <rect x={n.x - 62} y={n.y - 22} width="124" height="44" rx="6" fill="var(--card)" stroke="var(--line-strong)" />
          <circle cx={n.x - 42} cy={n.y} r="6" fill="var(--brand)" opacity="0.85" />
          <text x={n.x - 28} y={n.y + 4.5} fontSize="13" fill="var(--ink)" fontFamily="Inter, sans-serif">{n.label}</text>
        </g>
      ))}
    </svg>
  );
}

function TradeArt() {
  return (
    <svg viewBox="0 0 420 300" className="w-full max-w-md" role="img" aria-label="Order window and holdings table">
      <rect x="10" y="10" width="400" height="280" rx="8" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="30" y="34" width="150" height="232" rx="4" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="30" y="34" width="150" height="44" rx="4" fill="var(--brand)" />
      <rect x="44" y="50" width="60" height="9" rx="4.5" fill="var(--card)" opacity="0.9" />
      {[0, 1, 2].map((i) => <rect key={i} x="44" y={96 + i * 40} width="122" height="24" rx="3" fill="var(--card)" stroke="var(--line-strong)" />)}
      <rect x="44" y="224" width="122" height="26" rx="3" fill="var(--brand)" />
      <rect x="196" y="34" width="194" height="232" rx="4" fill="var(--card)" stroke="var(--line-strong)" />
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i}>
          <rect x="210" y={58 + i * 40} width="44" height="8" rx="4" fill="var(--skel)" />
          <rect x="300" y={58 + i * 40} width="30" height="8" rx="4" fill="var(--skel-2)" />
          <rect x="344" y={58 + i * 40} width="32" height="8" rx="4" fill={i % 3 === 1 ? "var(--tint-red)" : "var(--tint-green)"} />
          {i < 4 && <line x1="206" x2="380" y1={78 + i * 40} y2={78 + i * 40} stroke="var(--line)" />}
        </g>
      ))}
    </svg>
  );
}

function ChatArt() {
  return (
    <svg viewBox="0 0 420 300" className="w-full max-w-md" role="img" aria-label="Assistant conversation with cited sources">
      <rect x="10" y="10" width="400" height="280" rx="8" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="196" y="34" width="190" height="34" rx="6" fill="var(--brand)" />
      <rect x="34" y="86" width="260" height="84" rx="6" fill="var(--surface)" stroke="var(--line)" />
      {[0, 1, 2].map((i) => <rect key={i} x="50" y={102 + i * 18} width={200 - i * 50} height="8" rx="4" fill="var(--skel)" />)}
      <rect x="50" y="182" width="96" height="20" rx="3" fill="var(--brand-tint)" stroke="var(--tint-blue-line)" />
      <rect x="154" y="182" width="78" height="20" rx="3" fill="var(--brand-tint)" stroke="var(--tint-blue-line)" />
      <rect x="34" y="240" width="300" height="30" rx="3" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="342" y="240" width="44" height="30" rx="3" fill="var(--brand)" />
    </svg>
  );
}

function ScoreArt() {
  return (
    <svg viewBox="0 0 420 300" className="w-full max-w-md" role="img" aria-label="Financial health score of 72 out of 100">
      <rect x="10" y="10" width="400" height="280" rx="8" fill="var(--card)" stroke="var(--line-strong)" />
      <circle cx="120" cy="150" r="62" fill="none" stroke="var(--line)" strokeWidth="12" />
      <circle cx="120" cy="150" r="62" fill="none" stroke="var(--brand)" strokeWidth="12" strokeLinecap="round"
        strokeDasharray={`${0.72 * 390} 390`} transform="rotate(-90 120 150)" />
      <text x="120" y="161" textAnchor="middle" fontSize="32" fill="var(--ink)" fontFamily="Inter, sans-serif" fontWeight="300">72</text>
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i}>
          <rect x="220" y={78 + i * 32} width="70" height="8" rx="4" fill="var(--skel)" />
          <rect x="220" y={92 + i * 32} width="160" height="5" rx="2.5" fill="var(--line)" />
          <rect x="220" y={92 + i * 32} width={[128, 92, 150, 64, 110][i]} height="5" rx="2.5" fill="var(--brand)" />
        </g>
      ))}
    </svg>
  );
}

function QuoteArt() {
  return (
    <svg viewBox="0 0 420 300" className="w-full max-w-md" role="img" aria-label="Instrument search with a selected quote">
      <rect x="10" y="10" width="400" height="280" rx="8" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="30" y="30" width="360" height="30" rx="3" fill="var(--card)" stroke="var(--line-strong)" />
      <rect x="44" y="41" width="110" height="8" rx="4" fill="var(--line-strong)" />
      {[0, 1, 2, 3].map((i) => (
        <g key={i}>
          <rect x="30" y={76 + i * 46} width="200" height="40" rx="3" fill={i === 0 ? "var(--brand-tint)" : "var(--card)"} stroke="var(--line)" />
          <rect x="44" y={92 + i * 46} width="54" height="8" rx="4" fill="var(--skel)" />
          <rect x="190" y={92 + i * 46} width="26" height="8" rx="4" fill="var(--skel-2)" />
        </g>
      ))}
      <rect x="244" y="76" width="146" height="178" rx="3" fill="var(--card)" stroke="var(--line)" />
      <rect x="260" y="94" width="50" height="9" rx="4.5" fill="var(--skel)" />
      <rect x="260" y="116" width="104" height="22" rx="4" fill="var(--tint-blue)" />
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <line x1="256" x2="378" y1={156 + i * 30} y2={156 + i * 30} stroke="var(--line)" />
          <rect x="260" y={166 + i * 30} width="40" height="7" rx="3.5" fill="var(--line-strong)" />
          <rect x="330" y={166 + i * 30} width="44" height="7" rx="3.5" fill="var(--skel)" />
        </g>
      ))}
    </svg>
  );
}

/* ------------------------------------------------------------------ */
/* Content (describes only what the app actually does)                 */
/* ------------------------------------------------------------------ */

const TRUST = [
  { title: "Practise without risk", text: "Demo trading uses simulated money, so you can learn how orders and holdings work before using your own." },
  { title: "Answers you can check", text: "The assistant shows which articles each answer comes from, and says so when an answer isn't from them." },
  { title: "Clear about limits", text: "The assistant won't place trades, promise returns or tell you what to buy. Sensitive issues go to support." },
  { title: "One account for everything", text: "Trading practice, quotes, your portfolio and your financial health score, all behind a single login." },
];

const PRICING = [
  { price: "₹0", label: "Demo trading with ₹1,00,000 of simulated cash" },
  { price: "₹0", label: "Questions to the AI assistant" },
  { price: "₹0", label: "Financial health checks, as often as you like" },
];

/* ------------------------------------------------------------------ */

export default function Landing() {
  const { user } = useAuth();
  const signup = user ? "/dashboard" : "/login?signup=1";
  const go = (path: string) => (user ? path : "/login");

  const PRODUCTS = [
    {
      title: "Demo trade",
      text: "Place buy and sell orders with simulated money and watch your holdings and cash update instantly. Reset to ₹1,00,000 whenever you want a fresh start.",
      art: <TradeArt />,
      links: [{ label: "Try demo", to: go("/trade") }],
    },
    {
      title: "Market",
      text: "Search instruments by symbol or company name and see the latest quote, with the data source and timestamp shown alongside every price.",
      art: <QuoteArt />,
      links: [{ label: "Search instruments", to: go("/market") }],
    },
    {
      title: "Assistant",
      text: "Ask about investing and personal finance in plain language. Answers come from fien.si's knowledge base and list their sources.",
      art: <ChatArt />,
      links: [{ label: "Ask a question", to: go("/assistant") }],
    },
    {
      title: "Financial health",
      text: "Enter your income, expenses, savings and debt to get a score out of 100 across five areas, with the things to work on listed first.",
      art: <ScoreArt />,
      links: [{ label: "Check your score", to: go("/health") }],
    },
  ];

  return (
    <div className="min-h-screen bg-page text-ink">
      {/* NAV */}
      <header className="sticky top-0 z-20 border-b border-line bg-card">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
          <Link to="/" aria-label="fien.si home">
            <FeinWordmark />
          </Link>
          <nav className="flex items-center text-[15px]" aria-label="Main">
            {user ? (
              <Link to="/dashboard" className="px-3 py-2 text-muted hover:text-brand">Dashboard</Link>
            ) : (
              <Link to="/login?signup=1" className="px-3 py-2 text-muted hover:text-brand">Signup</Link>
            )}
            <a href="#about" className="hidden px-3 py-2 text-muted hover:text-brand sm:inline">About</a>
            <a href="#products" className="hidden px-3 py-2 text-muted hover:text-brand sm:inline">Products</a>
            <a href="#pricing" className="hidden px-3 py-2 text-muted hover:text-brand sm:inline">Pricing</a>
            <a href="#support" className="hidden px-3 py-2 text-muted hover:text-brand sm:inline">Support</a>
            {!user && <Link to="/login" className="px-3 py-2 text-muted hover:text-brand">Login</Link>}
            <ThemeToggle className="ml-2" />
          </nav>
        </div>
      </header>

      {/* HERO */}
      <section className="mx-auto max-w-6xl px-6 pt-14 pb-24 text-center">
        <HeroArt />
        <h1 className="mt-12 text-[2.5rem] font-medium leading-tight text-ink sm:text-[2.8rem]">Trade smarter with fien.si</h1>
        <p className="mx-auto mt-4 max-w-2xl text-xl text-muted">
          Practise trading, follow the markets, and understand your money, in one place.
        </p>
        <Link
          to={signup}
          className="mt-9 inline-block rounded-[3px] bg-brand-solid px-10 py-3 text-xl font-medium text-white transition-colors hover:bg-brand-solid-hover"
        >
          {user ? "Go to dashboard" : "Sign up for free"}
        </Link>
      </section>

      {/* TRUST / ABOUT */}
      <section id="about" className="scroll-mt-16">
        <div className="mx-auto grid max-w-6xl items-center gap-12 px-6 py-20 lg:grid-cols-2">
          <div>
            <h2 className="text-[2rem] font-medium text-ink">Learn with confidence</h2>
            <div className="mt-10 space-y-8">
              {TRUST.map((t) => (
                <div key={t.title}>
                  <h3 className="text-xl font-medium text-ink">{t.title}</h3>
                  <p className="mt-2 text-[1.05rem] leading-relaxed text-muted">{t.text}</p>
                </div>
              ))}
            </div>
          </div>
          <div>
            <EcosystemArt />
            <div className="mt-6 flex justify-center gap-10 text-[1.05rem]">
              <a href="#products" className="text-brand hover:text-ink">Explore our products →</a>
              <Link to={go("/trade")} className="text-brand hover:text-ink">Try demo →</Link>
            </div>
          </div>
        </div>
      </section>

      {/* PRICING */}
      <section id="pricing" className="scroll-mt-16">
        <div className="mx-auto grid max-w-6xl items-center gap-12 px-6 py-20 lg:grid-cols-5">
          <div className="lg:col-span-2">
            <h2 className="text-[2rem] font-medium text-ink">Free to learn</h2>
            <p className="mt-4 text-[1.05rem] leading-relaxed text-muted">
              Everything you need to practise and plan costs nothing. No subscription and no card required.
            </p>
            <Link to={signup} className="mt-6 inline-block text-[1.05rem] text-brand hover:text-ink">
              {user ? "Go to dashboard →" : "Create your account →"}
            </Link>
          </div>
          <div className="grid gap-px overflow-hidden rounded border border-line bg-line sm:grid-cols-3 lg:col-span-3">
            {PRICING.map((p) => (
              <div key={p.label} className="bg-card px-6 py-10 text-center">
                <p className="text-[3.25rem] font-light leading-none text-warn">{p.price}</p>
                <p className="mt-4 text-sm leading-relaxed text-muted">{p.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* PRODUCTS */}
      <section id="products" className="scroll-mt-16 border-t border-line">
        <div className="mx-auto max-w-6xl px-6 pt-20 text-center">
          <h2 className="text-[2rem] font-medium text-ink">Our products</h2>
          <p className="mt-3 text-lg text-muted">Simple tools that work together, in your browser.</p>
        </div>
        {PRODUCTS.map((p, i) => (
          <div key={p.title} className="mx-auto grid max-w-6xl items-center gap-12 px-6 py-16 md:grid-cols-2">
            <div className={`flex justify-center ${i % 2 ? "md:order-2" : ""}`}>{p.art}</div>
            <div className={i % 2 ? "md:pl-6" : "md:pl-10"}>
              <h3 className="text-[1.75rem] font-medium text-ink">{p.title}</h3>
              <p className="mt-4 text-[1.05rem] leading-relaxed text-muted">{p.text}</p>
              <div className="mt-6 flex gap-8">
                {p.links.map((l) => (
                  <Link key={l.label} to={l.to} className="text-[1.05rem] text-brand hover:text-ink">{l.label} →</Link>
                ))}
              </div>
            </div>
          </div>
        ))}
        <p className="mx-auto max-w-6xl px-6 pb-20 text-center text-[1.05rem] text-muted">
          Have a broker account? You can link it from your profile to bring in your real holdings.
        </p>
      </section>

      {/* CTA */}
      <section className="border-t border-line px-6 py-24 text-center">
        <h2 className="text-[2rem] font-medium text-ink">Open a fien.si account</h2>
        <p className="mt-3 text-lg text-muted">Start with demo trading. No money needed.</p>
        <Link
          to={signup}
          className="mt-9 inline-block rounded-[3px] bg-brand-solid px-10 py-3 text-xl font-medium text-white transition-colors hover:bg-brand-solid-hover"
        >
          {user ? "Go to dashboard" : "Sign up for free"}
        </Link>
      </section>

      {/* FOOTER */}
      <footer id="support" className="scroll-mt-16 border-t border-line bg-surface">
        <div className="mx-auto grid max-w-6xl gap-10 px-6 pt-14 pb-10 sm:grid-cols-2 lg:grid-cols-5">
          <div className="lg:col-span-2">
            <FeinWordmark />
            <p className="mt-4 text-sm text-subtle">© 2026 fien.si. All rights reserved.</p>
          </div>
          <FooterCol title="Products" links={[["Demo trade", go("/trade")], ["Market", go("/market")], ["Assistant", go("/assistant")], ["Financial health", go("/health")]]} />
          <FooterCol title="Account" links={user
            ? [["Dashboard", "/dashboard"], ["Profile", "/profile"], ["Notifications", "/notifications"]]
            : [["Sign up", "/login?signup=1"], ["Login", "/login"]]} />
          <FooterCol title="Support" links={[["Ask the assistant", go("/assistant")], ["About", "#about"], ["Pricing", "#pricing"]]} />
        </div>
        <div className="mx-auto max-w-6xl space-y-3 px-6 pb-12 text-xs leading-relaxed text-subtle">
          <p>
            Demo trading uses simulated money and does not place real orders. Quotes may be delayed; each quote shows
            its source and time.
          </p>
          <p>
            Answers from the assistant and financial health scores are general educational information based on what
            you enter. They are not personalised investment, tax or legal advice. Investments in securities are
            subject to market risks; read all related documents carefully before investing.
          </p>
          <p>
            Questions about your account? Ask the assistant. Anything about fraud, unauthorised transactions or
            complaints is flagged to the support team.
          </p>
        </div>
      </footer>
    </div>
  );
}

function FooterCol({ title, links }: { title: string; links: [string, string][] }) {
  return (
    <div>
      <p className="text-base font-medium text-ink">{title}</p>
      <ul className="mt-4 space-y-3 text-sm">
        {links.map(([label, to]) => (
          <li key={label}>
            {to.startsWith("#") ? (
              <a href={to} className="text-muted hover:text-brand">{label}</a>
            ) : (
              <Link to={to} className="text-muted hover:text-brand">{label}</Link>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
