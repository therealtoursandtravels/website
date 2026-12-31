// Phone notifications and emails for the office. Database triggers call this when a registration, request or enquiry arrives.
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
  return { mail: String(c?.office_mail_key ?? ""), secret: String(c?.office_alert_secret ?? ""), vapid: JSON.parse(c.office_vapid) as { publicKey: string; privateKey: string } };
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

const esc = (t: unknown) => String(t ?? "").replace(/[&<>"]/g, (x) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[x]!);
const OFFICE = "enquiry@therealtoursandtravels.com";
async function email(key: string, p: any) {
  if (!key) return 0;
  const urgent = p.urgent === true, title = String(p.title ?? "New enquiry").slice(0, 120).replace(/[\r\n]+/g, " ");
  const url = SITES[0] + (/^\/admin\//.test(String(p.url)) ? p.url : "/admin/"), d = String(p.phone ?? "").replace(/\D/g, ""), wa = d.length === 10 ? "91" + d : d.replace(/^0+/, "");
  const rows = (Array.isArray(p.lines) ? p.lines : []).filter((x: any) => Array.isArray(x) && x[1]).slice(0, 25).map((x: any) => `<tr><td style="padding:9px 12px;border-bottom:1px solid #eee;color:#666">${esc(x[0])}</td><td style="padding:9px 12px;border-bottom:1px solid #eee;font-weight:bold;color:#222">${esc(x[1])}</td></tr>`).join("");
  const btn = (h: string, t: string, bg: string) => `<a href="${esc(h)}" style="display:inline-block;background:${bg};color:#fff;text-decoration:none;font-weight:bold;padding:13px 22px;border-radius:24px;margin:6px 6px 0 0">${t}</a>`;
  const htmlContent = `<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;font-size:16px"><div style="background:${urgent ? "#b3121a" : "#7c2d32"};color:#fff;padding:18px 20px;border-radius:12px 12px 0 0;font-size:20px;font-weight:bold">${esc(title)}</div><div style="border:1px solid #eee;border-top:0;padding:16px;border-radius:0 0 12px 12px"><table style="width:100%;border-collapse:collapse">${rows}</table>${p.topup ? '<p style="background:#fdf5f5;border-radius:8px;padding:12px;margin:14px 0">First check that the money is in the bank account. Then approve.</p>' : ""}<p style="margin:14px 0 4px">${btn(url, urgent ? "Open and approve" : "Open", "#b3121a")}${wa.length >= 11 ? btn("https://wa.me/" + wa, "WhatsApp", "#25803f") : ""}</p></div></div>`;
  const res = await fetch("https://api.brevo.com/v3/smtp/email", { method: "POST", signal: AbortSignal.timeout(15000), headers: { "api-key": key, "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({ sender: { name: "The Real Tours and Travels Office", email: OFFICE }, to: [{ email: OFFICE }], subject: (urgent ? "🔴 " : "") + title, htmlContent, ...(urgent ? { headers: { "X-Priority": "1", Importance: "high" } } : {}) }) });
  if (!res.ok) { console.error("office email", res.status, (await res.text()).slice(0, 200)); return 0; }
  return 1;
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
      const [a, m] = await Promise.all([
        send(c.vapid, { title: String(p.title ?? "New enquiry").slice(0, 100), body: String(p.body ?? "").slice(0, 160), url: String(p.url ?? "/admin/"), urgent: p.urgent === true }),
        email(c.mail, p).catch((e) => { console.error("office email", String(e)); return 0; }),
      ]);
      return out({ ...a, email: m });
    }
    const { data: { user } } = await db.auth.getUser((req.headers.get("authorization") ?? "").replace(/^bearer /i, ""));
    const { data: admin } = user ? await db.from("admins").select("user_id").eq("user_id", user.id).maybeSingle() : { data: null };
    if (!user || !admin) return out({ error: "office_only" }, 403);
    const c = await config();
    if (p.do === "key") return out({ key: c.vapid.publicKey });
    if (p.do === "test") return out(await send(c.vapid, { title: "Phone alerts are on", body: "You will get new registrations and enquiries here.", url: "/admin/" }, user.id));
    if (p.do === "testmail") return out({ sent: await email(c.mail, { title: "Email alerts are on", url: "/admin/", lines: [["Status", "New agent registrations, wallet top-ups and enquiries will come to this email."]] }) });
    return out({ error: "invalid_input" }, 400);
  } catch (e) { console.error("office-alert", String(e)); return out({ error: "failed" }, 500); }
});
