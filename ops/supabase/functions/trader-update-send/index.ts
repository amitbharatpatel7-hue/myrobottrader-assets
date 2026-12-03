// trader-update-send: sends one approved My Robot Trader update to the people who signed up for them.
//
// POST {"slug": "<issue slug>"}, no auth (verify_jwt off), because the function can only ever do one thing:
// send an issue that is already in public.trader_issues with approved_at set, to people who were on the list
// when it was approved, each of them once. Calling it from outside sends nothing new.
//   - approved_at is set only on Amit's "send" (hub D36: every email to the list needs it).
//   - An issue can be sent for 3 days after approval; later sign-ups never get an old issue.
//   - Each (issue, subscriber) is claimed in trader_sends before the send; a failed send releases the claim.
//   - Nothing goes out if the unsubscribe page is not live.
// Call it again while "remaining" is above zero. Secrets: RESEND_API_KEY (already set in this project).
const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const RESEND = Deno.env.get("RESEND_API_KEY");
const FROM = "My Robot Trader <hello@myrobottrader.com>";
const REPLY_TO = "hello@myrobottrader.com";
const WINDOW_DAYS = 3;
const BATCH = 80;                   // per call; Resend allows 2 a second, the function has about 150 seconds
const UNSUB_PAGE = "https://myrobottrader.com/unsubscribe/";
const UNSUB_API = `${URL_}/functions/v1/trader-unsubscribe`;
const SLUG = /^[a-z0-9-]{3,60}$/;

const db = (path: string, init: RequestInit = {}) =>
  fetch(`${URL_}/rest/v1/${path}`, {
    ...init,
    headers: { apikey: SRK, Authorization: `Bearer ${SRK}`, "Content-Type": "application/json", ...(init.headers || {}) },
  });
const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

Deno.serve(async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  if (!RESEND) return json(503, { error: "RESEND_API_KEY not set; nothing sent" });

  let slug = "";
  try { slug = String((await req.json())?.slug || ""); } catch { /* no body */ }
  if (!SLUG.test(slug)) return json(400, { error: "slug required" });

  // Never send an email whose unsubscribe link would be broken.
  const page = await fetch(UNSUB_PAGE, { method: "HEAD" }).catch(() => null);
  if (!page || !page.ok) return json(503, { error: "unsubscribe page not live; nothing sent" });

  const since = new Date(Date.now() - WINDOW_DAYS * 864e5).toISOString();
  const found = await db(`trader_issues?slug=eq.${slug}&approved_at=gte.${encodeURIComponent(since)}&select=slug,subject,html,body_text,approved_at`);
  if (!found.ok) return json(500, { error: "issue lookup failed", status: found.status });
  const issue = (await found.json())[0];
  if (!issue) return json(200, { sent: 0, remaining: 0, note: "no approved issue with that slug in the last 3 days; nothing sent" });
  if (!issue.html.includes("{{UNSUB_URL}}") || !issue.body_text.includes("{{UNSUB_URL}}")) {
    return json(500, { error: "issue has no unsubscribe placeholder; nothing sent" });
  }

  // Everyone on the list when it was approved and still subscribed, minus those already sent this issue.
  const subs = await db(`trader_updates?unsubscribed_at=is.null&created_at=lte.${encodeURIComponent(issue.approved_at)}&select=id,email,unsub_token&order=id.asc&limit=5000`);
  const done = await db(`trader_sends?issue_slug=eq.${slug}&select=subscriber_id&limit=5000`);
  if (!subs.ok || !done.ok) return json(500, { error: "list lookup failed" });
  const sentIds = new Set((await done.json()).map((r: { subscriber_id: number }) => r.subscriber_id));
  const todo: { id: number; email: string; unsub_token: string }[] = (await subs.json()).filter((s: { id: number }) => !sentIds.has(s.id));

  let sent = 0, failed = 0;
  for (const s of todo.slice(0, BATCH)) {
    // Claim first, so two calls at once can never both send.
    const claim = await db("trader_sends", {
      method: "POST", headers: { Prefer: "return=representation,resolution=ignore-duplicates" },
      body: JSON.stringify({ issue_slug: slug, subscriber_id: s.id }),
    });
    const claimed = claim.ok ? await claim.json() : [];
    if (!claimed.length) continue;

    const unsubUrl = `${UNSUB_PAGE}?t=${s.unsub_token}`;
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${RESEND}`, "Content-Type": "application/json", "Idempotency-Key": `trader-update-${slug}-${s.id}` },
      body: JSON.stringify({
        from: FROM, to: [s.email], reply_to: REPLY_TO, subject: issue.subject,
        html: issue.html.replaceAll("{{UNSUB_URL}}", unsubUrl),
        text: issue.body_text.replaceAll("{{UNSUB_URL}}", unsubUrl),
        headers: { "List-Unsubscribe": `<${UNSUB_API}?t=${s.unsub_token}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" },
        tags: [{ name: "kind", value: "trader_update" }, { name: "issue", value: slug }],
      }),
    });
    if (r.ok) {
      sent++;
      const id = (await r.json().catch(() => ({})))?.id;
      if (id) await db(`trader_sends?issue_slug=eq.${slug}&subscriber_id=eq.${s.id}`, { method: "PATCH", body: JSON.stringify({ resend_id: id }) });
    } else {
      failed++;
      await db(`trader_sends?issue_slug=eq.${slug}&subscriber_id=eq.${s.id}`, { method: "DELETE" });
    }
    await sleep(550);
  }
  return json(200, { sent, failed, remaining: Math.max(0, todo.length - sent) });
});
