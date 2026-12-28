// Online payments for www.therealtoursandtravels.com – the AMOUNT IS ALWAYS SET HERE, never by the customer.
//
// Secrets (Supabase → Edge Functions → Secrets):
//   RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET   – Razorpay Dashboard → Account & Settings → API Keys
//   RAZORPAY_WEBHOOK_SECRET (optional)     – Razorpay Dashboard → Webhooks (URL = this function's URL)
//
// Actions (POST JSON {action, ...}):
//   create  – customer: visa / passport / car, agent: wallet top-up. Works out the price from the application/quote + the
//             published price list (/pay_catalog.json), applies coupon & reward points, creates a Razorpay order.
//   verify  – customer: after checkout, checks the signature + the amount with Razorpay, marks the payment paid.
//   link    – admin: Razorpay payment link for any confirmed amount (tours, flights, visas on request…).
//   refresh – admin: re-checks unpaid orders/links with Razorpay.
//   status  – anyone: is online payment set up?
// Razorpay webhooks (x-razorpay-signature header) are also accepted.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const SB_URL = Deno.env.get("SUPABASE_URL")!;
const SR = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const KID = Deno.env.get("RAZORPAY_KEY_ID") ?? "";
const KSEC = Deno.env.get("RAZORPAY_KEY_SECRET") ?? "";
const WHSEC = Deno.env.get("RAZORPAY_WEBHOOK_SECRET") ?? "";
const SITE = "https://www.therealtoursandtravels.com";
const ALLOWED = [SITE, "https://therealtoursandtravels.com"];
const db = createClient(SB_URL, SR, { auth: { persistSession: false } });

function cors(origin: string | null) {
  const o = origin && (ALLOWED.includes(origin) || origin.startsWith("http://localhost")) ? origin : ALLOWED[0];
  return {
    "Access-Control-Allow-Origin": o,
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}
class UserErr extends Error {
  constructor(msg: string, public code = 400) { super(msg); }
}
const inr = (n: number) => "₹" + Math.round(n).toLocaleString("en-IN");
const clip = (s: unknown, n: number) => (s == null ? null : String(s).trim().slice(0, n) || null);

// ---------- Razorpay ----------
async function rzp(path: string, method = "GET", body?: unknown) {
  const r = await fetch("https://api.razorpay.com/v1" + path, {
    method,
    headers: { Authorization: "Basic " + btoa(KID + ":" + KSEC), "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    console.error("razorpay", path, r.status, JSON.stringify(j));
    throw new UserErr("The payment gateway did not respond. Please try again, or WhatsApp us on 98431 21212.", 502);
  }
  return j;
}
async function hmacHex(key: string, msg: string) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const s = await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(msg));
  return [...new Uint8Array(s)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
function safeEq(a: string, b: string) {
  if (a.length !== b.length) return false;
  let x = 0;
  for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return x === 0;
}

// ---------- price list (built by build.py from the same data the pages show) ----------
let CAT: any = null, CAT_AT = 0;
async function catalog() {
  if (CAT && Date.now() - CAT_AT < 5 * 60_000) return CAT;
  for (const u of [SITE + "/pay_catalog.json?t=" + Date.now(), "https://raw.githubusercontent.com/therealtoursandtravels/website/main/pay_catalog.json"]) {
    try {
      const r = await fetch(u, { headers: { "Cache-Control": "no-cache" } });
      if (r.ok) { CAT = await r.json(); CAT_AT = Date.now(); return CAT; }
    } catch (_) { /* try next */ }
  }
  if (CAT) return CAT;
  throw new UserErr("Prices could not be loaded right now. Please try again in a minute.", 503);
}

// ---------- who is calling ----------
async function userFrom(req: Request) {
  const t = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  if (!t || t.split(".").length !== 3) return null;
  const { data } = await db.auth.getUser(t);
  return data?.user ?? null;
}
async function isAdmin(uid: string) {
  const { data } = await db.from("admins").select("user_id").eq("user_id", uid).maybeSingle();
  return !!data;
}
async function pointsBalance(uid: string) {
  const { data } = await db.from("reward_ledger").select("points,expires_at").eq("user_id", uid);
  const now = Date.now();
  return Math.max(0, (data || []).filter((r: any) => !r.expires_at || Date.parse(r.expires_at) > now).reduce((a: number, r: any) => a + r.points, 0));
}

// ---------- create ----------
async function create(b: any, req: Request) {
  if (!KID || !KSEC) throw new UserErr("Online payment is being set up. Please WhatsApp us on 98431 21212 and we will send you a secure payment link.", 503);
  const kind = String(b.kind || "");
  let ref = String(b.ref || "").trim().toUpperCase();
  let base = 0, desc = "", name: string | null = null, phone: string | null = null, email: string | null = null;
  const details: Record<string, unknown> = {};

  if (kind === "car") {
    const { data: q } = await db.from("car_quotes").select("*").eq("ref", ref).maybeSingle();
    if (!q) throw new UserErr("We could not find this quote. Please WhatsApp us on 98431 21212.", 404);
    if (q.status !== "sent") throw new UserErr(`This quote is already ${q.status}. For help, WhatsApp us on 98431 21212.`, 409);
    base = Number(q.total);
    desc = `Car booking ${q.ref} – ${q.trip}`.slice(0, 250);
    name = q.customer_name;
    const ct = String(q.customer_contact || "");
    if (/@/.test(ct)) email = ct; else if (ct.replace(/\D/g, "").length >= 10) phone = ct;
    Object.assign(details, { trip: q.trip, pickup: q.pickup_at, car: q.car, pax: q.pax });
  } else if (kind === "visa" || kind === "passport") {
    if (!/^[0-9A-F]{8}$/.test(ref)) throw new UserErr("Invalid reference number.");
    const lo = ref.toLowerCase();
    const { data: rows } = await db.from("visa_applications").select("*")
      .gte("id", `${lo}-0000-0000-0000-000000000000`).lte("id", `${lo}-ffff-ffff-ffff-ffffffffffff`).limit(1);
    const app = rows && rows[0];
    if (!app) throw new UserErr("We could not find this application. Please WhatsApp us on 98431 21212.", 404);
    if (Date.now() - Date.parse(app.created_at) > 60 * 86400_000) throw new UserErr("This application is older than 60 days – please WhatsApp us for a payment link.", 410);
    const isPass = /passport/i.test(app.visa_type || "");
    if ((kind === "passport") !== isPass) throw new UserErr("This reference belongs to a different service.");
    const n = Math.max(1, Math.min(50, Number(app.travellers) || 1));
    const cat = await catalog();
    let each = 0, label = "";
    if (isPass) {
      const p = cat.passport?.[app.country];
      if (!p) throw new UserErr("Our team will confirm the amount for this service and send you a payment link.", 422);
      const bk = String(b.booklet) === "60" && p.each60 ? 60 : 36;
      each = bk === 60 ? p.each60 : p.each36;
      label = `${app.country}${p.each60 ? ` · ${bk} pages` : ""}`;
      details.booklet = bk;
    } else {
      const list: any[] = cat.visa?.[app.country] || [];
      const o = list.find((x) => x.key === b.option);
      if (!o) throw new UserErr("Please choose your visa option to see the amount – or our team will confirm it on WhatsApp.", 422);
      each = o.each;
      label = o.label;
      details.option = o.key;
    }
    base = each * n;
    desc = `${label} – ${n} applicant${n > 1 ? "s" : ""} × ${inr(each)} (ref ${ref})`.slice(0, 250);
    name = app.full_name; phone = app.phone; email = app.email;
    Object.assign(details, { each, applicants: n, application_id: app.id, country: app.country });
  } else if (kind === "agent_wallet") {
    const u = await userFrom(req);
    if (!u) throw new UserErr("Please log in again to add money.", 401);
    const { data: a } = await db.from("agents").select("company,contact_name,phone,email,status,agent_code").eq("user_id", u.id).maybeSingle();
    if (!a || a.status !== "approved") throw new UserErr("Only approved agents can add money to a wallet.", 403);
    base = Math.round(Number(b.amount));
    if (!(base >= 1000 && base <= 500000)) throw new UserErr("Enter an amount between ₹1,000 and ₹5,00,000.");
    ref = "AW-" + crypto.randomUUID().slice(0, 8).toUpperCase();
    desc = `Agent wallet top-up – ${a.company} (${a.agent_code || ""})`.slice(0, 250);
    name = a.contact_name; phone = a.phone; email = a.email;
    b.coupon = null; b.use_points = false;
  } else {
    throw new UserErr("Unknown payment type.");
  }
  if (!(base > 0)) throw new UserErr("Amount not available – please WhatsApp us.", 422);

  // coupon (checked again here – the page only shows it)
  let coupon: string | null = null, cdisc = 0;
  if (b.coupon) {
    const { data: c } = await db.rpc("coupon_check", { c: String(b.coupon), amount: base, service: kind });
    if (!c || !c.ok) throw new UserErr((c && c.msg) || "This coupon code is not valid.");
    coupon = c.code; cdisc = Math.min(Number(c.discount) || 0, base);
  }
  // reward points (logged-in customers; up to 10% of the booking; deducted only when the payment succeeds)
  const user = await userFrom(req);
  let pts = 0;
  if (b.use_points && user) {
    const bal = await pointsBalance(user.id);
    pts = Math.max(0, Math.min(bal, Math.floor(base * 0.10), Math.floor(base - cdisc - 1)));
  }
  const amount = Math.max(1, Math.round(base - cdisc - pts));

  if (b.gstin) details.gstin = clip(b.gstin, 15);
  if (b.company) details.company = clip(b.company, 120);
  if (b.state) details.gst_state = clip(b.state, 60);

  const order = await rzp("/orders", "POST", {
    amount: amount * 100, currency: "INR", receipt: `${ref}-${Date.now().toString(36)}`.slice(0, 40),
    notes: { ref, kind, description: desc.slice(0, 250), coupon: coupon || "", points: String(pts) },
  });
  const { error } = await db.from("payments").insert({
    ref, kind, description: desc, base_amount: base, coupon, coupon_discount: cdisc, points: pts, amount,
    rzp_order_id: order.id, user_id: user?.id ?? null, customer_name: name, phone, email,
    gstin: (details.gstin as string) || null, details,
  });
  if (error) { console.error(error); throw new UserErr("Could not start the payment. Please try again.", 500); }
  return {
    key: KID, order_id: order.id, amount: amount * 100, currency: "INR", ref, description: desc,
    base, coupon, coupon_discount: cdisc, points: pts, total: amount,
    prefill: { name: name || "", email: email || "", contact: (phone || "").replace(/[^0-9+]/g, "") },
  };
}

// ---------- mark paid (shared by verify / refresh / webhook) ----------
// adds a paid top-up to the agent wallet; the database lets each payment in only once, so calling again is safe
async function creditWallet(row: any) {
  if (row.kind !== "agent_wallet") return;
  const { error } = await db.rpc("agent_wallet_topup", { p_payment: row.id });
  if (error) {
    console.error("wallet top-up", row.id, error);
    throw new UserErr("Your payment is received, but the wallet balance is not updated yet. We will add it shortly.", 500);
  }
}
async function markPaid(row: any, paymentId: string, paidPaise: number) {
  if (row.status === "paid") { await creditWallet(row); return row; }
  if (Math.round(paidPaise) !== Math.round(Number(row.amount) * 100)) {
    console.error("amount mismatch", row.id, paidPaise, row.amount);
    await db.from("payments").update({ status: "failed", rzp_payment_id: paymentId, updated_at: new Date().toISOString(),
      details: { ...row.details, error: `amount mismatch: paid ${paidPaise / 100}` } }).eq("id", row.id);
    throw new UserErr("The amount paid does not match the booking. Our team will contact you.", 409);
  }
  const { data: upd } = await db.from("payments").update({ status: "paid", rzp_payment_id: paymentId, paid_at: new Date().toISOString(), updated_at: new Date().toISOString() })
    .eq("id", row.id).neq("status", "paid").select().maybeSingle();
  if (!upd) { await creditWallet(row); return row; } // already marked by another path
  await creditWallet(upd);
  if (row.points > 0 && row.user_id) {
    await db.from("reward_ledger").insert({ user_id: row.user_id, points: -row.points, kind: "redeem", ref: row.ref.slice(0, 60), note: "Used on booking (paid online)" });
  }
  const note = `💳 Paid online ${inr(Number(row.amount))} on ${new Date().toLocaleDateString("en-IN", { timeZone: "Asia/Kolkata" })} – Razorpay ${paymentId}` +
    (row.coupon ? ` · coupon ${row.coupon}` : "") + (row.points ? ` · ${row.points} points` : "");
  if (row.kind === "car") {
    await db.from("car_quotes").update({ status: "paid" }).eq("ref", row.ref);
  } else if ((row.kind === "visa" || row.kind === "passport") && row.details?.application_id) {
    const { data: app } = await db.from("visa_applications").select("admin_notes").eq("id", row.details.application_id).maybeSingle();
    await db.from("visa_applications").update({ admin_notes: ((app?.admin_notes ? app.admin_notes + "\n" : "") + note).slice(0, 4000), updated_at: new Date().toISOString() })
      .eq("id", row.details.application_id);
  }
  return upd;
}

async function verify(b: any) {
  if (!KSEC) throw new UserErr("Online payment is not set up.", 503);
  const oid = String(b.order_id || ""), pid = String(b.payment_id || ""), sig = String(b.signature || "");
  if (!oid || !pid || !sig) throw new UserErr("Missing payment details.");
  if (!safeEq(await hmacHex(KSEC, oid + "|" + pid), sig)) throw new UserErr("Payment could not be verified. If money was deducted, WhatsApp us on 98431 21212 with your reference.", 400);
  const { data: row } = await db.from("payments").select("*").eq("rzp_order_id", oid).maybeSingle();
  if (!row) throw new UserErr("Payment record not found.", 404);
  let p = await rzp("/payments/" + encodeURIComponent(pid));
  if (p.order_id !== oid) throw new UserErr("Payment does not belong to this order.", 400);
  if (p.status === "authorized") p = await rzp(`/payments/${encodeURIComponent(pid)}/capture`, "POST", { amount: p.amount, currency: p.currency || "INR" });
  if (p.status !== "captured") throw new UserErr("The payment is not complete yet. If money was deducted, it will be confirmed shortly or refunded by your bank.", 409);
  const done = await markPaid(row, pid, Number(p.amount));
  return { ok: true, ref: done.ref, amount: Number(done.amount), payment_id: pid, description: done.description };
}

// ---------- admin ----------
async function requireAdmin(req: Request) {
  const u = await userFrom(req);
  if (!u || !(await isAdmin(u.id))) throw new UserErr("Admins only.", 403);
  return u;
}
async function link(b: any, req: Request) {
  const u = await requireAdmin(req);
  if (!KID || !KSEC) throw new UserErr("Add RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in Supabase → Edge Functions → Secrets first.", 503);
  const amount = Math.round(Number(b.amount));
  if (!(amount >= 1 && amount <= 5_000_000)) throw new UserErr("Enter an amount between ₹1 and ₹50,00,000.");
  const desc = clip(b.description, 250);
  if (!desc) throw new UserErr("Enter what the payment is for.");
  const ref = (clip(b.ref, 30) || "PL-" + crypto.randomUUID().slice(0, 6)).toUpperCase();
  const phone = (String(b.phone || "").replace(/[^0-9]/g, "").slice(-10)) || null;
  const email = clip(b.email, 160), name = clip(b.name, 120);
  const customer: Record<string, string> = {};
  if (name) customer.name = name; if (phone) customer.contact = "+91" + phone; if (email) customer.email = email;
  const pl = await rzp("/payment_links", "POST", {
    amount: amount * 100, currency: "INR", accept_partial: false, description: desc,
    reference_id: `${ref}-${Date.now().toString(36)}`.slice(0, 40),
    customer, notify: { sms: !!(phone && b.notify), email: !!(email && b.notify) }, reminder_enable: true,
    notes: { ref, created_by: u.email || "" },
  });
  await db.from("payments").insert({ ref, kind: "link", description: desc, base_amount: amount, amount, rzp_link_id: pl.id, rzp_link_url: pl.short_url,
    customer_name: name, phone, email, created_by: u.id, details: {} });
  return { ok: true, ref, amount, url: pl.short_url };
}
async function refresh(req: Request) {
  await requireAdmin(req);
  if (!KID || !KSEC) return { ok: true, updated: 0 };
  const { data: rows } = await db.from("payments").select("*").eq("status", "created").gte("created_at", new Date(Date.now() - 30 * 86400_000).toISOString()).limit(60);
  let n = 0;
  for (const r of rows || []) {
    try {
      if (r.rzp_link_id) {
        const pl = await rzp("/payment_links/" + r.rzp_link_id);
        if (pl.status === "paid") { const p = (pl.payments || []).find((x: any) => x.status === "captured") || {}; await markPaid(r, p.payment_id || "link", Number(pl.amount_paid)); n++; }
        else if (["cancelled", "expired"].includes(pl.status)) await db.from("payments").update({ status: "cancelled", updated_at: new Date().toISOString() }).eq("id", r.id);
      } else if (r.rzp_order_id) {
        const ps = await rzp(`/orders/${r.rzp_order_id}/payments`);
        const p = (ps.items || []).find((x: any) => x.status === "captured");
        if (p) { await markPaid(r, p.id, Number(p.amount)); n++; }
      }
    } catch (e) { console.error("refresh", r.id, e); }
  }
  // any paid top-up that did not reach the wallet
  const { data: tops } = await db.from("payments").select("id,kind").eq("kind", "agent_wallet").eq("status", "paid").gte("paid_at", new Date(Date.now() - 30 * 86400_000).toISOString()).limit(200);
  for (const t of tops || []) { try { await creditWallet(t); } catch (_) { /* logged above */ } }
  return { ok: true, updated: n };
}

// ---------- webhook ----------
async function webhook(raw: string, sig: string) {
  if (!WHSEC) return new Response("webhook secret not set", { status: 400 });
  if (!safeEq(await hmacHex(WHSEC, raw), sig)) return new Response("bad signature", { status: 401 });
  const ev = JSON.parse(raw);
  const p = ev.payload?.payment?.entity;
  try {
    if (ev.event === "payment_link.paid") {
      const id = ev.payload?.payment_link?.entity?.id;
      const { data: row } = await db.from("payments").select("*").eq("rzp_link_id", id).maybeSingle();
      if (row && p) await markPaid(row, p.id, Number(p.amount));
    } else if ((ev.event === "payment.captured" || ev.event === "order.paid") && p?.order_id) {
      const { data: row } = await db.from("payments").select("*").eq("rzp_order_id", p.order_id).maybeSingle();
      if (row) await markPaid(row, p.id, Number(p.amount));
    }
  } catch (e) { console.error("webhook", e); }
  return new Response("ok");
}

Deno.serve(async (req) => {
  const h = cors(req.headers.get("origin"));
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  const sig = req.headers.get("x-razorpay-signature");
  if (sig) return webhook(await req.text(), sig);
  if (req.method !== "POST") return new Response("POST only", { status: 405, headers: h });
  try {
    const b = await req.json().catch(() => ({}));
    let out: unknown;
    switch (b.action) {
      case "status": out = { ready: !!(KID && KSEC) }; break;
      case "create": out = await create(b, req); break;
      case "verify": out = await verify(b); break;
      case "link": out = await link(b, req); break;
      case "refresh": out = await refresh(req); break;
      default: throw new UserErr("Unknown action.");
    }
    return new Response(JSON.stringify(out), { headers: { ...h, "Content-Type": "application/json" } });
  } catch (e) {
    const code = e instanceof UserErr ? e.code : 500;
    if (!(e instanceof UserErr)) console.error(e);
    return new Response(JSON.stringify({ error: e instanceof UserErr ? e.message : "Something went wrong. Please try again, or WhatsApp us on 98431 21212." }),
      { status: code, headers: { ...h, "Content-Type": "application/json" } });
  }
});
