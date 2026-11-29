import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../lib/api";
import { Card, Empty } from "../components/ui";

/** Zerodha redirects here with ?request_token=…&status=success&state=… after login. */
export default function BrokerCallback() {
  const [params] = useSearchParams();
  const nav = useNavigate();
  const [err, setErr] = useState<string | null>(null);
  const once = useRef(false); // StrictMode runs effects twice; the token is single-use

  useEffect(() => {
    if (once.current) return;
    once.current = true;
    const status = params.get("status");
    const requestToken = params.get("request_token");
    const state = params.get("state");
    if (status !== "success" || !requestToken || !state) {
      setErr("Zerodha login was cancelled or didn't complete.");
      return;
    }
    api
      .post("/broker/link/callback", { state, auth_code: requestToken })
      .then(() => nav("/profile?broker=connected", { replace: true }))
      .catch((e: Error) => setErr(e.message));
  }, [params, nav]);

  return (
    <Card className="mx-auto max-w-md">
      {err ? (
        <Empty title="Couldn't connect Zerodha" hint={err}>
          <Link to="/profile" className="mt-5 inline-block text-sm text-brand hover:text-ink">
            Back to profile
          </Link>
        </Empty>
      ) : (
        <Empty title="Connecting your Zerodha account…" hint="This only takes a moment." />
      )}
    </Card>
  );
}
