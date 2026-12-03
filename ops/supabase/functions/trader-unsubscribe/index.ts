// trader-unsubscribe: stops My Robot Trader update emails for one sign-up.
//
// POST only (a GET would let email link-scanners unsubscribe people by accident):
//   - from myrobottrader.com/unsubscribe/ : JSON {"t": "<token>"}
//   - one-click from Gmail/Apple Mail (RFC 8058): POST ?t=<token> with body "List-Unsubscribe=One-Click"
// The token is the row's random unsub_token, so nobody can unsubscribe someone else by guessing.
// Always answers {"ok": true}, so it can't be used to test whether a token exists.
// Same design as waitlist-unsubscribe in myrobotisa-assets; a separate list, so a separate function.
const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const ORIGINS = ["https://myrobottrader.com", "https://www.myrobottrader.com"];
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

Deno.serve(async (req) => {
  const origin = req.headers.get("Origin") || "";
  const cors: Record<string, string> = ORIGINS.includes(origin)
    ? { "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", Vary: "Origin" }
    : {};
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
  if (req.method !== "POST") return new Response("POST only", { status: 405, headers: cors });

  let t = new URL(req.url).searchParams.get("t") || "";
  if (!t && (req.headers.get("Content-Type") || "").includes("application/json")) {
    try { t = String((await req.json())?.t || ""); } catch { /* ignore */ }
  }
  if (UUID.test(t)) {
    await fetch(`${URL_}/rest/v1/trader_updates?unsub_token=eq.${t}&unsubscribed_at=is.null`, {
      method: "PATCH",
      headers: { apikey: SRK, Authorization: `Bearer ${SRK}`, "Content-Type": "application/json" },
      body: JSON.stringify({ unsubscribed_at: new Date().toISOString() }),
    });
  }
  return new Response(JSON.stringify({ ok: true }), { status: 200, headers: { ...cors, "Content-Type": "application/json" } });
});
