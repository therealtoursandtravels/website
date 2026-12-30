"""Offers & rewards page (/offers/): welcome bonus, refer & earn, points per service, live coupon codes (from Supabase)."""
from visa import SB_URL, SB_KEY
from account import STORE_KEY
import season, offer_goa, beat

POINTS = [("Holiday / customised package", 500), ("Cruise booking", 250), ("Flight booking", 100), ("Hotel booking", 100),
          ("Visa", 50), ("Passport", 50), ("Travel insurance", 25)]

def offers_page(root, cta_band):
    rows = "".join(f'<tr><td>{n}</td><td><b>{p} points</b></td><td>₹{p} off next trip</td></tr>' for n, p in POINTS)
    return f"""<section class="hero"><div class="wrap"><div><div class="crumbs"><a href="{root}">Home</a> › Offers &amp; Rewards</div><h1>Offers &amp; Rewards</h1><p>Earn reward points on every booking, get a welcome bonus, refer friends and use coupon codes – 1 point = ₹1 off your next trip.</p></div></div></section>
{offer_goa.section(root)}
<section class="ofsec"><div class="wrap">
{season.offers(root)}
{beat.band(root)}
<div class="ofgrid">
<div class="ofcard of1"><span class="ofic">🎁</span><h3>100 welcome points</h3><p>Create your free account and get 100 reward points straight away.</p><a class="btn gold" href="{root}account/#signup">Create free account</a></div>
<div class="ofcard of2"><span class="ofic">🤝</span><h3>Refer &amp; earn</h3><p>Share your code from My Account. When your friend makes their first booking, you <b>both</b> get 100 points.</p><a class="btn outline" href="{root}account/">Get my referral code</a></div>
<div class="ofcard of3"><span class="ofic">⭐</span><h3>Points on every booking</h3><p>Flights, hotels, cruises, holidays, visas, passports and insurance – every paid booking earns points.</p><a class="btn outline" href="#points">See points table</a></div>
</div>
<div class="ofcoup"><div class="ofhead" style="margin:0 0 12px"><h2 style="margin:0">Coupon codes</h2><p class="lead" style="margin:4px 0 0">Log in or register to get your code. Then share it with our team when you book, or enter it when you pay online.</p></div>
<div id="ofList" class="ofcodes"><p class="meta">Loading current offers…</p></div></div>
<div id="points" class="oftable"><h2>Reward points per booking</h2><table><thead><tr><th>Service</th><th>You earn</th><th>Worth</th></tr></thead><tbody>{rows}</tbody></table>
<ul class="ticks ofrules"><li>1 point = ₹1. Points can pay up to 10% of a booking.</li><li>Points are added after your booking is confirmed and paid, and are valid for 12 months.</li><li>Welcome points are given once per account; referral points are given once, on your friend's first booking. Each booking earns points only once.</li><li>Please log in to use your reward points and coupon codes.</li><li>Points and coupons have no cash value and cannot be transferred. The Real Tours and Travels may change or end offers at any time; bookings already made are not affected.</li></ul></div>
</div></section>
{cta_band()}
<script>addEventListener('DOMContentLoaded',async function(){{
 // The code itself is only given to logged-in customers (the database also refuses it to anyone else)
 let tok=null;try{{if(localStorage.getItem('{STORE_KEY}')&&window.rttClient){{const c=await window.rttClient();const s=await c.auth.getSession();tok=s.data.session?s.data.session.access_token:null;}}}}catch(_){{}}
 fetch("{SB_URL}/rest/v1/coupons?select="+(tok?"code,":"")+"title,description,kind,amount,max_discount,min_amount,valid_to,valid_from&active=eq.true&show_on_site=eq.true&order=created_at.desc",{{headers:{{apikey:"{SB_KEY}",Authorization:"Bearer "+(tok||"{SB_KEY}")}}}})
 .then(r=>r.json()).then(d=>{{const el=document.getElementById('ofList');const td=new Date(Date.now()+330*6e4).toISOString().slice(0,10);if(Array.isArray(d))d=d.filter(k=>(!k.valid_to||k.valid_to>=td)&&(!k.valid_from||k.valid_from<=td));const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,x=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[x]);
  if(!Array.isArray(d)&&!tok){{el.innerHTML='<p class="meta">Coupons are for registered customers.</p><a class="btn gold ofin" href="/account/">Log in or register to see them</a>';el.querySelector('.ofin').addEventListener('click',()=>{{try{{localStorage.setItem('rtt_next','/offers/#ofList');}}catch(_){{}}}});return;}}
  if(!Array.isArray(d)||!d.length){{el.innerHTML='<p class="meta">New coupon codes are coming soon – meanwhile, create your free account for 100 welcome points.</p>';return;}}
  el.innerHTML=d.map(k=>'<div class="ofcode"><div><b>'+esc(k.title)+'</b><small>'+(k.min_amount>0?'Min booking ₹'+Number(k.min_amount).toLocaleString('en-IN')+' · ':'')+(k.valid_to?'Valid till '+new Date(k.valid_to+'T00:00').toLocaleDateString('en-IN',{{dateStyle:'medium'}}):'Limited period')+'</small>'+(k.description?'<small>'+esc(k.description)+'</small>':'')+'</div>'+(k.code?'<button type="button" class="ofcp" data-c="'+esc(k.code)+'">'+esc(k.code)+' <span>Copy</span></button>':'<a class="ofcp ofin" href="/account/">Log in to get code</a>')+'</div>').join('');
  el.querySelectorAll('.ofin').forEach(b=>b.addEventListener('click',()=>{{try{{localStorage.setItem('rtt_next','/offers/#ofList');}}catch(_){{}}}}));
  el.querySelectorAll('button.ofcp').forEach(b=>b.addEventListener('click',()=>{{navigator.clipboard&&navigator.clipboard.writeText(b.dataset.c);b.querySelector('span').textContent='Copied ✓';}}));
 }}).catch(()=>{{document.getElementById('ofList').innerHTML='<p class="meta">Could not load offers right now.</p>';}});
}});</script>"""

CSS = """
.ofsec{padding-top:0!important}
.ofgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.ofcard{background:#fff;border:1px solid var(--line);border-radius:18px;padding:28px 26px;display:flex;flex-direction:column;gap:14px;box-shadow:0 10px 26px rgba(60,20,25,.06)}
.ofcard h3{margin:0;font-size:20px}.ofcard p{margin:0;color:var(--muted);flex:1}.ofcard .btn{align-self:flex-start;padding:9px 18px;font-size:14.5px}
.ofic{font-size:30px}.of1{background:linear-gradient(180deg,#fdf3f3,#fff)}
.ofcoup{margin-top:36px;background:var(--bg);border:1px solid var(--line);border-radius:18px;padding:28px 26px}
.ofcodes{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px}
.ofcode{display:flex;justify-content:space-between;align-items:center;gap:10px;background:#fff;border:1px dashed var(--crimson);border-radius:14px;padding:18px 20px}
.ofcode b{display:block}.ofcode small{display:block;color:var(--muted);font-size:12.5px}
.ofcp{border:0;background:var(--crimson);color:#fff;border-radius:10px;padding:8px 12px;font:700 14px monospace;letter-spacing:1px;cursor:pointer;white-space:nowrap}.ofcp span{font:500 11px 'Jost',sans-serif;opacity:.85;margin-left:4px}
.ofcp{flex-shrink:0}a.ofcp{text-decoration:none;text-align:center;font:600 14px 'Jost',sans-serif;letter-spacing:0}#ofList>.ofin{color:#fff;text-align:center}
@media(max-width:600px){#ofList .ofcode{flex-direction:column;align-items:stretch}#ofList .ofcp{padding:11px 12px}}
.oftable{margin-top:28px}.oftable table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}.oftable th,.oftable td{padding:11px 14px;border-bottom:1px solid var(--line);text-align:left}.oftable th{background:var(--bg);font-size:13.5px}
.ofrules{margin-top:14px;font-size:14.5px}
@media(max-width:800px){.ofgrid{grid-template-columns:1fr}}
"""
