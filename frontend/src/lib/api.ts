// Thin typed fetch wrapper. Single origin via the gateway, so just /api/v1/...
const TOKEN_KEY = "fein_access_token";
const REFRESH_KEY = "fein_refresh_token";

export const tokens = {
  get access() { return localStorage.getItem(TOKEN_KEY); },
  get refresh() { return localStorage.getItem(REFRESH_KEY); },
  set(access: string, refresh: string) {
    localStorage.setItem(TOKEN_KEY, access);
    localStorage.setItem(REFRESH_KEY, refresh);
  },
  clear() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

export class ApiError extends Error {
  code: string;
  status: number;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

// Fired when the session can't be recovered; AuthProvider listens and signs out.
export const SESSION_EXPIRED_EVENT = "fein:session-expired";

// Access tokens live 15 min. On a 401 we swap the refresh token for a new pair
// once — shared across concurrent requests, since refresh tokens are rotated and
// a second parallel refresh with the old token would be rejected.
let refreshing: Promise<boolean> | null = null;

function refreshTokens(): Promise<boolean> {
  const refresh = tokens.refresh;
  if (!refresh) return Promise.resolve(false);
  refreshing ??= (async () => {
    try {
      const res = await fetch("/api/v1/auth/refresh", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refresh }),
      });
      if (!res.ok) return false;
      const t: TokenPair = await res.json();
      tokens.set(t.access_token, t.refresh_token);
      return true;
    } catch {
      return false;
    } finally {
      refreshing = null;
    }
  })();
  return refreshing;
}

// Endpoints where a 401 means "bad credentials", not "access token expired".
const NO_REFRESH = ["/auth/login", "/auth/register", "/auth/refresh", "/auth/logout"];

async function request<T>(method: string, path: string, body?: unknown, extraHeaders?: Record<string, string>, retried = false): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json", ...extraHeaders };
  if (tokens.access) headers["Authorization"] = `Bearer ${tokens.access}`;

  const p = path.startsWith("/") ? path : `/${path}`;
  const res = await fetch(`/api/v1${p}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (res.status === 401 && !retried && tokens.refresh && !NO_REFRESH.includes(p)) {
    if (await refreshTokens()) return request<T>(method, path, body, extraHeaders, true);
    tokens.clear();
    window.dispatchEvent(new Event(SESSION_EXPIRED_EVENT));
  }

  if (res.status === 204) return undefined as T;

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = data?.error ?? {};
    throw new ApiError(res.status, err.code ?? "ERROR", err.message ?? res.statusText);
  }
  return data as T;
}

export const api = {
  get: <T>(p: string) => request<T>("GET", p),
  post: <T>(p: string, body?: unknown, h?: Record<string, string>) => request<T>("POST", p, body, h),
  put: <T>(p: string, body?: unknown) => request<T>("PUT", p, body),
  del: <T>(p: string) => request<T>("DELETE", p),
};

// ---- Domain types ----
export interface User { id: string; email: string; full_name: string | null; role: string; }
export interface TokenPair { access_token: string; refresh_token: string; expires_in: number; }
export interface Balance { available_balance: number; pending_deposits: number; }
export interface Summary { total_value: number; total_cost: number; total_unrealized_pl: number; allocation: { sector: string; value: number; weight: number }[]; }
export interface DemoAccount { cash_balance: number; starting_cash: number; }
export interface Holding { symbol: string; quantity: number; avg_price: number; }
export interface Quote { symbol: string; price: number; currency: string; source: string; as_of: string; delayed: boolean; }
export interface Instrument { id: string; symbol: string; name: string; exchange: string; sector: string | null; }
export interface ChatReply { response: string; status: string; citations: { title: string; source: string }[]; disclaimer: string; }
export interface HealthReport { score: number; band: string; dimensions: Record<string, number>; top_risks: string[]; actions: string[]; }
export interface Onboarding { current_step: string; kyc_status: string; }
export interface BrokerConnection { broker: string; status: string; external_account_id: string | null; account_name: string | null; token_expires_at: string | null; last_error: string | null; }
export interface BrokerHolding { symbol: string; exchange: string | null; quantity: number; average_price: number; last_price: number; pnl: number; day_change_percentage: number; }
export interface BrokerFunds { available_cash: number; net: number; used_margin: number; }
export interface BrokerHealth { status: string; healthy: boolean; detail: string; }
export interface Notification { id: string; channel: string; category: string; title: string; body: string; read_at: string | null; created_at: string; }
export interface Goal { name: string; target_amount: number; horizon_months: number; }
export interface Profile { user_id: string; display_name: string | null; risk_profile: string; base_currency: string; goals: Goal[]; communication_prefs: { email: boolean; push: boolean; marketing: boolean }; }
export interface LiveOrderTicket { exchange: "NSE" | "BSE"; symbol: string; side: "BUY" | "SELL"; quantity: number; order_type: "MARKET" | "LIMIT"; price?: number; }
export interface LiveOrderResult { id: string; status: "pending" | "placed" | "rejected" | "unknown"; broker_order_id: string | null; message: string | null; symbol: string; side: string; quantity: number; }
export interface BrokerOrder { order_id: string; exchange: string | null; symbol: string | null; side: string | null; quantity: number; filled_quantity: number; order_type: string | null; product: string | null; price: number; average_price: number; status: string | null; status_message: string | null; placed_at: string | null; cancellable: boolean; }
