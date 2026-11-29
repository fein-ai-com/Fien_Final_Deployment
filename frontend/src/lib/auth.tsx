import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import { api, SESSION_EXPIRED_EVENT, tokens, TokenPair, User } from "./api";

interface AuthCtx {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName: string) => Promise<void>;
  logout: () => void;
}

const Ctx = createContext<AuthCtx>(null!);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  async function loadMe() {
    if (!tokens.access) { setLoading(false); return; }
    try {
      setUser(await api.get<User>("/auth/me"));
    } catch {
      tokens.clear();
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadMe();
    // Refresh token expired/revoked: drop the user so routes redirect to /login.
    const onExpired = () => setUser(null);
    window.addEventListener(SESSION_EXPIRED_EVENT, onExpired);
    return () => window.removeEventListener(SESSION_EXPIRED_EVENT, onExpired);
  }, []);

  async function login(email: string, password: string) {
    const t = await api.post<TokenPair>("/auth/login", { email, password });
    tokens.set(t.access_token, t.refresh_token);
    setUser(await api.get<User>("/auth/me"));
  }

  async function register(email: string, password: string, fullName: string) {
    await api.post("/auth/register", { email, password, full_name: fullName });
    await login(email, password);
  }

  function logout() {
    const r = tokens.refresh;
    if (r) api.post("/auth/logout", { refresh_token: r }).catch(() => {});
    tokens.clear();
    setUser(null);
  }

  return <Ctx.Provider value={{ user, loading, login, register, logout }}>{children}</Ctx.Provider>;
}
