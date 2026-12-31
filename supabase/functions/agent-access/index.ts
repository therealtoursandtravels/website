// Agent logins. The office gives an approved agent a one-time password; the agent sets a new one at the first login.
// issue: office only. set_password: only the agent who is logged in with a one-time password.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const SITES = ["https://www.therealtoursandtravels.com", "https://therealtoursandtravels.com"];
const DAYS = 7;
const loginId = (code: string) => code.toLowerCase() + "@agents.therealtoursandtravels.com"; // a login name only, no mail goes there
function oneTime() { // easy to read and type: no 0/O, 1/I/L
  const ch = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"; let s = "";
  while (s.length < 8) { const b = crypto.getRandomValues(new Uint8Array(1))[0]; if (b < 248) s += ch[b % 31]; }
  return s.slice(0, 4) + "-" + s.slice(4);
}
Deno.serve(async (req) => {
  const origin = req.headers.get("origin") ?? "";
  const h = { "Access-Control-Allow-Origin": SITES.includes(origin) ? origin : SITES[0], "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS", "Vary": "Origin", "Content-Type": "application/json", "Cache-Control": "no-store" };
  const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: h });
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return out({ error: "POST only" }, 405);
  let p: any; try { p = await req.json(); } catch { return out({ error: "bad_json" }, 400); }
  const { data: { user } } = await db.auth.getUser((req.headers.get("authorization") ?? "").replace(/^bearer /i, ""));
  if (!user) return out({ error: "login" }, 401);
  try {
    if (p.do === "issue") {
      const { data: admin } = await db.from("admins").select("user_id").eq("user_id", user.id).maybeSingle();
      if (!admin) return out({ error: "office_only" }, 403);
      if (!/^[0-9a-f-]{36}$/.test(String(p.application ?? ""))) return out({ error: "invalid_input" }, 400);
      const { data: a } = await db.from("agent_applications").select("id,company,contact_name,phone,email,status,agent_code,login_user").eq("id", p.application).maybeSingle();
      if (!a || a.status !== "approved" || !a.agent_code) return out({ error: "not_approved" }, 400);
      const password = oneTime();
      const app_metadata = { agent_app: a.id, must_change: true, temp_until: new Date(Date.now() + DAYS * 86400000).toISOString() };
      if (a.login_user) {
        const { error } = await db.auth.admin.updateUserById(a.login_user, { password, app_metadata });
        if (error) throw error;
        await db.rpc("agent_end_sessions", { p_user: a.login_user }); // a new password ends every old login
      } else {
        const { data, error } = await db.auth.admin.createUser({ email: loginId(a.agent_code), password, email_confirm: true, app_metadata, user_metadata: { full_name: a.contact_name } });
        if (error || !data.user) throw error ?? new Error("no user");
        const { error: e2 } = await db.from("agent_applications").update({ login_user: data.user.id }).eq("id", a.id);
        if (e2) { await db.auth.admin.deleteUser(data.user.id); throw e2; }
      }
      return out({ code: a.agent_code, password, company: a.company, name: a.contact_name, phone: a.phone, email: a.email, days: DAYS });
    }
    if (p.do === "set_password") {
      const m = user.app_metadata ?? {}, pw = String(p.password ?? "");
      if (!m.agent_app || m.must_change !== true) return out({ error: "not_needed" }, 400);
      if (new Date(m.temp_until ?? 0) < new Date()) return out({ error: "expired" }, 403);
      if (pw.length < 8 || pw.length > 72) return out({ error: "length" }, 400);
      const { error: e1 } = await db.rpc("agent_activate", { p_user: user.id, p_app: m.agent_app });
      if (e1) return out({ error: "not_approved" }, 403);
      const { error } = await db.auth.admin.updateUserById(user.id, { password: pw, app_metadata: { must_change: false, temp_until: null } });
      if (error) return out({ error: /weak|pwned|different/i.test(error.message) ? "weak" : "failed" }, 400);
      return out({ ok: true });
    }
    return out({ error: "invalid_input" }, 400);
  } catch (e) { console.error("agent-access", e instanceof Error ? e.message : String(e)); return out({ error: "failed" }, 500); }
});
