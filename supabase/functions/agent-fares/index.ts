// Group (series) fares for the B2B agent portal ONLY.
// The supplier's agreement does not allow these fares on customer (B2C) pages, comparison sites or other platforms.
// So: a login is required, the login must be an approved agent (or our office), and no other page may call this function.
// The supplier's key and login are kept encrypted in the database (Vault). They never reach the browser. Never name the supplier here.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";

let BASE = ""; // from the office settings table
let KEY = "", USER = "", PASS = ""; // typed by the office on the admin page, kept encrypted in Vault
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const SITES = ["https://www.therealtoursandtravels.com", "https://therealtoursandtravels.com"];
const CODE = /^[A-Z]{3}$/, DATE = /^\d{4}-\d{2}-\d{2}$/;
const MON: Record<string, string> = { Jan: "01", Feb: "02", Mar: "03", Apr: "04", May: "05", Jun: "06", Jul: "07", Aug: "08", Sep: "09", Oct: "10", Nov: "11", Dec: "12" };

let tok = "", tokEnd = 0;
class Up extends Error {}

async function call(path: string, body?: unknown, auth = true): Promise<any> {
  const headers: Record<string, string> = { "api-key": KEY, "Content-Type": "application/json", Accept: "application/json" };
  if (auth) headers.Authorization = await token();
  const r = await fetch(BASE + path, { method: body ? "POST" : "GET", headers, body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(20000) });
  const t = await r.text();
  if (r.status === 401 && auth) tok = "";
  let j: any = null;
  try { j = JSON.parse(t); } catch { /* not JSON */ }
  if (!r.ok || !j) throw new Up(`${path} ${r.status} ${String(j?.message ?? "").slice(0, 120)}`);
  return j;
}
async function login(): Promise<any> {
  const j = await call("/login", { Username: USER, Password: PASS }, false);
  if (!j.token) throw new Up(`login refused ${String(j.message ?? "").slice(0, 120)}`);
  tok = /^bearer /i.test(j.token) ? j.token : "Bearer " + j.token;
  tokEnd = Date.now() + (Math.max(120, Number(j.expiration) || 3000) - 90) * 1000;
  return j.user ?? {};
}
async function token(): Promise<string> { if (!tok || Date.now() > tokEnd) await login(); return tok; }

async function cached(k: string, minutes: number) {
  const { data } = await db.from("agent_fare_cache").select("data,at").eq("k", k).maybeSingle();
  return data && Date.now() - new Date(data.at).getTime() < minutes * 60000 ? data.data : null;
}
const keep = (k: string, data: unknown) => db.from("agent_fare_cache").upsert({ k, data, at: new Date().toISOString() });
const list = (j: any) => {
  if (Array.isArray(j?.data)) return j.data;
  if (String(j?.code ?? "200") === "200" || /not found/i.test(j?.message ?? "")) return [];
  throw new Up(`answer ${j?.code} ${String(j?.message ?? "").slice(0, 120)}`);
};
const iso = (d: string) => String(d).replaceAll("/", "-").slice(0, 10);

Deno.serve(async (req) => {
  const origin = req.headers.get("origin") ?? "";
  const h = {
    "Access-Control-Allow-Origin": SITES.includes(origin) ? origin : SITES[0],
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS", "Vary": "Origin", "Content-Type": "application/json", "Cache-Control": "no-store",
  };
  const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: h });
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return out({ error: "POST only" }, 405);

  // Who is asking? The public website key is not a login, so customers and visitors stop here.
  const { data: { user } } = await db.auth.getUser((req.headers.get("authorization") ?? "").replace(/^bearer /i, ""));
  if (!user) return out({ error: "login" }, 401);
  const [{ data: agent }, { data: admin }, { data: set }] = await Promise.all([
    db.from("agents").select("user_id,status").eq("user_id", user.id).maybeSingle(),
    db.from("admins").select("user_id").eq("user_id", user.id).maybeSingle(),
    db.from("agent_fare_settings").select("*").eq("id", 1).single(),
  ]);
  if (!admin && agent?.status !== "approved") return out({ error: "agents_only" }, 403);
  BASE = String(set?.base_url ?? "").replace(/\/$/, "");
  const { data: L } = await db.rpc("agent_fare_login");
  const nk = String(L?.agent_fares_key ?? ""), nu = String(L?.agent_fares_user ?? ""), np = String(L?.agent_fares_pass ?? "");
  if (nk !== KEY || nu !== USER || np !== PASS) { KEY = nk; USER = nu; PASS = np; tok = ""; }
  const ready = !!(BASE && KEY && USER && PASS);
  let p: any;
  try { p = await req.json(); } catch { return out({ error: "bad_json" }, 400); }
  if (p.do === "status" && !admin) return out({ live: ready && !!set?.live });
  if (!admin && !set?.live) return out({ error: "off" }, 503);
  if (!ready) return out({ error: "not_configured", missing: admin ? [!KEY && "key", !USER && "login ID", !PASS && "password"].filter(Boolean) : undefined }, 503);

  try {
    if (p.do === "status") { // office only: connection check with our own balance
      const u = await login();
      return out({ live: !!set.live, connected: true, account: u.agency_name ?? "", balance: Number(u.balance) || 0 });
    }
    if (p.do === "sectors") {
      let s = await cached("sectors", 360);
      if (!s) {
        s = list(await call("/sectors")).map((x: any) => {
          const n = String(x.Sector ?? "").split("//").map((y) => y.trim()), o = String(x.Origin ?? "").trim(), d = String(x.Destination ?? "").trim();
          return { o, d, name: n.filter(Boolean).join(" to ") || `${o} to ${d}` };
        }).filter((x: any) => CODE.test(x.o) && CODE.test(x.d));
        await keep("sectors", s);
      }
      return out({ sectors: s });
    }
    const o = String(p.from ?? "").toUpperCase(), d = String(p.to ?? "").toUpperCase();
    if (!CODE.test(o) || !CODE.test(d) || o === d) return out({ error: "invalid_input" }, 400);
    if (p.do === "dates") {
      const k = `dates ${o}${d}`;
      let s = await cached(k, 60);
      if (!s) {
        s = list(await call("/availability", { origin: o, destination: d })).map((x: string) => {
          const m = String(x).match(/^(\d{2})-([A-Za-z]{3})-(\d{4})$/);
          return m && MON[m[2]] ? `${m[3]}-${MON[m[2]]}-${m[1]}` : "";
        }).filter(Boolean).sort();
        await keep(k, s);
      }
      return out({ dates: s });
    }
    if (p.do !== "search") return out({ error: "invalid_input" }, 400);
    const date = String(p.date ?? ""), A = Number(p.adults), C = Number(p.children || 0), I = Number(p.infants || 0);
    const today = new Date(Date.now() + 5.5 * 3600000).toISOString().slice(0, 10);
    if (!DATE.test(date) || date < today || ![A, C, I].every((n) => Number.isInteger(n) && n >= 0) || A < 1 || A + C > 9 || I > A) return out({ error: "invalid_input" }, 400);

    // Few searches must reach the supplier for each booking, so answers are kept for 10 minutes and each agent has a daily limit.
    const k = `search ${o}${d} ${date} ${A}-${C}-${I}`;
    let rows = await cached(k, 10);
    if (!rows) {
      if (!admin) {
        const { count } = await db.from("agent_fare_searches").select("id", { count: "exact", head: true }).eq("user_id", user.id).eq("upstream", true).gte("at", new Date(Date.now() - 86400000).toISOString());
        if ((count ?? 0) >= set.daily_limit) return out({ error: "limit" }, 429);
      }
      await db.from("agent_fare_searches").insert({ user_id: user.id, k, upstream: true });
      rows = list(await call("/search", { origin: o, destination: d, departure_date: date.replaceAll("-", "/"), adult: A, child: C, infant: I }));
      await keep(k, rows);
    }
    // An agent can have a margin of his own; otherwise the standard margin applies.
    const { data: own, error: ownErr } = await db.from("agent_fare_margins").select("markup_pct,markup_flat").eq("agent_id", user.id).maybeSingle();
    if (ownErr) throw new Error("margin not read");
    const M = own ?? set;
    // Our price is never below the supplier's published fare.
    const up = (n: number) => Math.ceil(n * (1 + Number(M.markup_pct) / 100) + Number(M.markup_flat));
    const fares = rows.filter((x: any) => Number(x.price) > 0 && Number(x.pax) >= A + C).map((x: any) => {
      const seat = Math.max(Math.ceil(Number(x.price)), up(Number(x.price))), inf = Math.ceil(Number(x.infant_price) || 0);
      const kg = parseInt(x.cabin_baggage) || 0, hand = parseInt(x.hand_luggage) || 0; // the supplier calls check-in baggage "cabin_baggage"
      return {
        airline: String(x.airline ?? ""), flight: String(x.flight_number ?? ""), from: o, to: d,
        date: iso(x.departure_date), dep: String(x.departure_time ?? ""), arr: String(x.arival_time ?? ""), arr_date: iso(x.arival_date ?? x.departure_date),
        route: String(x.flight_route ?? "").replace("Non - Stop", "Non-stop"), seats: Math.min(9, Number(x.pax)), bag: kg, hand,
        international: !!x.isinternational, seat, infant: inf, total: seat * (A + C) + inf * I,
      };
    }).filter((f: any) => f.bag >= 15).sort((a: any, b: any) => a.total - b.total || a.dep.localeCompare(b.dep));
    return out({ fares });
  } catch (e) {
    console.error("agent-fares", e instanceof Error ? e.message : String(e));
    return out({ error: "upstream", detail: admin && e instanceof Up ? e.message : undefined }, 502);
  }
});
