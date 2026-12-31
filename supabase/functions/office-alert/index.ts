// Phone notifications for the office. Database triggers call this when a registration, request or enquiry arrives.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const SITES = ["https://www.therealtoursandtravels.com", "https://therealtoursandtravels.com"];

async function config() {
  let { data: c } = await db.rpc("office_alert_config");
  if (!c?.office_vapid) { // made once, on the server, and kept encrypted in Vault
    await db.rpc("office_vapid_save", { p: JSON.stringify(webpush.generateVAPIDKeys()) });
    ({ data: c } = await db.rpc("office_alert_config"));
  }
  return { secret: String(c?.office_alert_secret ?? ""), vapid: JSON.parse(c.office_vapid) as { publicKey: string; privateKey: string } };
}
function same(a: string, b: string) {
  if (!a || a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}
async function send(vapid: { publicKey: string; privateKey: string }, msg: unknown, user?: string) {
  webpush.setVapidDetails("mailto:enquiry@therealtoursandtravels.com", vapid.publicKey, vapid.privateKey);
  let q = db.from("office_push_subs").select("id,endpoint,p256dh,auth");
  if (user) q = q.eq("user_id", user);
  const { data } = await q;
  let ok = 0;
  await Promise.all((data ?? []).map(async (s) => {
    try { await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } }, JSON.stringify(msg), { TTL: 86400, urgency: "high" }); ok++; }
    catch (e) {
      const c = (e as { statusCode?: number }).statusCode;
      if (c === 404 || c === 410) await db.from("office_push_subs").delete().eq("id", s.id); // phone turned alerts off
      else console.error("push", c ?? String(e));
    }
  }));
  return { sent: ok, phones: (data ?? []).length };
}

Deno.serve(async (req) => {
  const origin = req.headers.get("origin") ?? "";
  const h = { "Access-Control-Allow-Origin": SITES.includes(origin) ? origin : SITES[0], "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS", "Vary": "Origin", "Content-Type": "application/json" };
  const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: h });
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return out({ error: "POST only" }, 405);
  let p: any; try { p = await req.json(); } catch { return out({ error: "bad_json" }, 400); }
  try {
    const given = req.headers.get("x-alert-secret");
    if (given !== null) {
      const c = await config();
      if (!same(given, c.secret)) return out({ error: "no" }, 401);
      return out(await send(c.vapid, { title: String(p.title ?? "New enquiry").slice(0, 80), body: String(p.body ?? "").slice(0, 160), url: String(p.url ?? "/admin/") }));
    }
    const { data: { user } } = await db.auth.getUser((req.headers.get("authorization") ?? "").replace(/^bearer /i, ""));
    const { data: admin } = user ? await db.from("admins").select("user_id").eq("user_id", user.id).maybeSingle() : { data: null };
    if (!user || !admin) return out({ error: "office_only" }, 403);
    const c = await config();
    if (p.do === "key") return out({ key: c.vapid.publicKey });
    if (p.do === "test") return out(await send(c.vapid, { title: "Phone alerts are on", body: "You will get new registrations and enquiries here.", url: "/admin/" }, user.id));
    return out({ error: "invalid_input" }, 400);
  } catch (e) { console.error("office-alert", String(e)); return out({ error: "failed" }, 500); }
});
