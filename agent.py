"""B2B travel agent portal (/agent/) and the admin drawer for agents.
Data: Supabase tables agents, agent_wallet_ledger, agent_bookings (RLS) + RPCs agent_wallets,
admin_agent_update, admin_agent_wallet, admin_agent_confirm."""

import groupfare

AGENT_CSS = """
.ag-per{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin:0 0 10px}.ag-per label{display:grid;gap:4px;font-size:14px;color:var(--muted);flex:1 1 130px;max-width:190px}.ag-per input{width:100%;min-width:0;border:1px solid var(--line);border-radius:10px;padding:10px;font:inherit}.ag-pane .btn{border:1px solid var(--red)}.ag-pane .btn.outline{background:#fff}.ag-per .btn{padding:10px 18px!important;font-size:14px}
.agp{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px;margin:0 0 20px}.agp>div{border:1px solid var(--line);border-radius:14px;padding:16px}.agp>div[hidden]{display:none}.agp b{color:var(--wine)}.agp small{color:var(--muted)}.agp-q{text-align:center}.agp-q img{display:block;image-rendering:pixelated;margin:10px auto;max-width:100%;height:auto}.agp-id,.agp dd{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.agp-id{justify-content:center;font-weight:600;margin:0 0 6px}.agp .btn{padding:5px 14px!important;font-size:13px;min-height:36px}.agp dl{display:grid;grid-template-columns:auto 1fr;gap:8px 14px;margin:12px 0;align-items:center}.agp dt{color:var(--muted);font-size:14px}.agp dd{margin:0;font-weight:600;overflow-wrap:anywhere}
.ag-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;border-top:4px solid var(--red)}
.ag-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.ag-pw{position:relative;display:block}.ag-pw input{padding-right:54px!important}.ag-pw button{position:absolute;right:4px;top:0;bottom:0;margin:auto 0;width:44px;height:44px;border:0;background:none;color:var(--muted);cursor:pointer;display:grid;place-items:center}.ag-pw button[aria-pressed=true]{color:var(--red)}.ag-pw button[aria-pressed=false] .sl{display:none}.ag-form .ag-keep{display:flex;align-items:center;gap:10px;font-weight:500}.ag-form .ag-keep input{width:20px;height:20px;margin:0;flex:none;accent-color:var(--red)}
.ag-pay{border:0;margin:0;padding:0;display:grid;gap:8px;min-width:0}.ag-pay legend{font-size:13px;font-weight:600;color:var(--muted);padding:0;margin-bottom:6px}.ag-form .ag-pay label{display:flex;align-items:center;gap:12px;border:1px solid var(--line);border-radius:12px;padding:11px 12px;cursor:pointer;color:var(--ink)}.ag-form .ag-pay label:has(input:checked){border-color:var(--red);background:#fdf5f5}.ag-form .ag-pay input{width:18px;height:18px;margin:0;flex:none;accent-color:var(--red)}.ag-pay span{flex:1;min-width:0;font-size:15px}.ag-pay small{display:block;font-weight:400;font-size:12.5px;color:var(--muted)}.ag-pay em{font-style:normal;font-weight:700;font-size:15px;white-space:nowrap}
.pdmsg{margin:0;font-size:13.5px}.pdmsg:empty{display:none}.pdmsg.ok{color:#1b7a3a}.pdmsg.err{color:#b3121a}.paidok{background:#eef7f0;border:1px solid #b9dcc3;color:#1d4d2c;border-radius:14px;padding:14px 16px;margin-top:12px;text-align:left;line-height:1.6}
.ag-stat b{display:block;font-family:'Playfair Display',serif;font-size:30px;color:var(--red)}.ag-stat span{color:var(--muted);font-size:14px}
.ag-form{display:grid;gap:12px}.ag-form label{display:grid;gap:5px;font-size:13px;font-weight:600;color:var(--muted)}
.ag-form input,.ag-form select,.ag-form textarea{font:500 15.5px 'Jost',sans-serif;color:var(--ink);padding:11px 12px;border:1px solid var(--line);border-radius:12px;background:#fff;width:100%;min-width:0}
.ag-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.ag-form button{justify-self:start;border:0;cursor:pointer;font-family:inherit}
.ag-tbl{width:100%;border-collapse:collapse;font-size:14px}.ag-tbl th,.ag-tbl td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}.ag-tbl th{color:var(--muted);font-weight:600}
.ag-tbl .neg{color:var(--red)}.ag-tbl .pos{color:#1b7f3b}
.ag-msg{min-height:18px;font-size:14px}.ag-msg.err{color:var(--red)}.ag-msg.ok{color:#1b7f3b}
.ag-prev{border:1px dashed var(--line);border-radius:14px;padding:14px;margin-bottom:16px}.ag-prev .ah{display:flex;gap:14px;align-items:center}.ag-prev .ah b{font-size:19px;display:block}.ag-prev .ah em,.ag-prev .ah small{display:block;color:var(--muted);font-size:13.5px}
.ag-top{padding:26px 0 40px!important}.ag-gate{max-width:460px;margin:0 auto;background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px}.ag-gate h1{font-size:28px;margin:0 0 14px;text-align:center;line-height:1.2}
.ag-pick{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:18px}.ag-pick button{min-height:52px;border:1.5px solid #9b3a3f;border-radius:12px;background:#fff;color:#9b3a3f;font:600 17px 'Jost',sans-serif;cursor:pointer}.ag-pick button.on{background:#9b3a3f;color:#fff}.ag-pick button:focus-visible{outline:3px solid #d9a9ab;outline-offset:2px}
.ag-gate .ag-form button{justify-self:stretch;justify-content:center;text-align:center;box-shadow:none}.ag-gate .btn.outline{background:#fff;border:1px solid var(--line)!important;color:var(--ink)}.ag-gate .ag-msg{margin:0}.ag-form[hidden]{display:none}
.ag-docs{border:1px solid var(--line);border-radius:14px;padding:14px;margin:0;display:grid;gap:14px;min-width:0}.ag-docs legend{font-weight:600;font-size:18px;padding:0 6px}.ag-docs .meta{margin:0}.ag-docs label[hidden]{display:none}.ag-docs input{padding:9px}.ag-dl{list-style:none;padding:0;margin:0 0 14px;display:grid;gap:6px}.ag-dl .ok{color:#1b7f3b}.ag-dl .no{color:var(--red)}
.ag-lnk{display:flex;flex-wrap:wrap;gap:4px 18px;justify-content:space-between;margin:0}.ag-gate .ag-lnk button{border:0;background:none;padding:8px 0;color:#9b3a3f;font:600 15px 'Jost',sans-serif;cursor:pointer;text-decoration:underline}.ag-gate .hp{position:absolute;left:-9999px}#ag_ty{text-align:center;outline:0}#ag_ty h2{font-size:24px;line-height:1.25}.ag-gate label.ag-gst[hidden],.ag-gate label.ag-iata[hidden]{display:none}
.ag-get{list-style:none;padding:0;margin:14px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px}.ag-get b{display:block;font-size:18px}
.ag-tabs{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}.ag-tabs button{border:1px solid var(--line);background:#fff;border-radius:999px;padding:8px 16px;font:600 14px 'Jost',sans-serif;cursor:pointer;color:#555}.ag-tabs button.on{background:var(--wine);border-color:var(--wine);color:#fff}
"""


BRAND_FIELDS = """<div class="ag-row"><label>Full company name* (as on your certificate)<input name="company" required maxlength="120"></label><label>Contact person*<input name="contact_name" required maxlength="120"></label></div>
<div class="ag-row"><label>Mobile*<input name="phone" required maxlength="20" inputmode="tel"></label><label>Email*<input name="email" type="email" required maxlength="160"></label></div>
<label>Office address<input name="address" maxlength="300"></label>
<div class="ag-row"><label>City<input name="city" maxlength="80"></label><label>Website<input name="website" maxlength="120" placeholder="www.youragency.com"></label></div>
<div class="ag-row"><label>Do you have GST?<select name="has_gst"><option value="false">No</option><option value="true">Yes</option></select></label><label class="ag-gst">GSTIN<input name="gstin" maxlength="20"></label></div>
<div class="ag-row"><label>Is the company IATA listed?<select name="has_iata"><option value="false">No</option><option value="true">Yes</option></select></label><label class="ag-iata">IATA number<input name="iata" maxlength="20"></label></div>
<div class="ag-row"><label>PAN<input name="pan" maxlength="12"></label><label>Other registration (TAAI, TAFI, Tourism dept…)<input name="other_reg" maxlength="120"></label></div>
<label>Tagline on your documents (optional)<input name="brand_tagline" maxlength="120"></label>
<label>Your logo (PNG / JPG, up to 1 MB)<input name="logo" type="file" accept="image/png,image/jpeg,image/webp"></label>"""


DOC_FIELDS = """<fieldset class="ag-docs"><legend>Documents</legend><p class="meta">PDF or photo, up to 5 MB each. Only our team can open them.</p>
<label data-doc="pan">PAN card* (company, or owner / director)<input name="d_pan" type="file" accept="application/pdf,image/*"></label>
<label data-doc="gst">GST certificate*<input name="d_gst" type="file" accept="application/pdf,image/*"></label>
<label data-doc="iata">IATA certificate*<input name="d_iata" type="file" accept="application/pdf,image/*"></label>
<label data-doc="business">Company proof* (any one: Shop Establishment, MSME / Udyam or company registration certificate)<input name="d_business" type="file" accept="application/pdf,image/*"></label>
<label data-doc="travel">Travel agent proof* (any one: tourism registration, TAAI / TAFI or other membership, or an airline / supplier agent letter)<input name="d_travel" type="file" accept="application/pdf,image/*"></label>
<label data-doc="board">Photo of your shop / office name board*<input name="d_board" type="file" accept="image/*"></label></fieldset>"""


def agent_page(root, WA, PHONE, cta_band):
    return f"""<style>#jpop,#goaPop{{display:none!important}}</style><section class="ag-top"><div class="wrap" style="max-width:1000px" id="ag">
<div id="ag_load" class="meta" hidden>Loading…</div>

<div id="ag_out"><div class="ag-gate"><h1>Travel agents</h1>
<div class="ag-pick" role="tablist"><button type="button" role="tab" id="agt_r" aria-controls="ag_reg" aria-selected="false" data-pick="reg">Register now</button><button type="button" role="tab" id="agt_l" aria-controls="ag_login" aria-selected="true" class="on" data-pick="login">Log in</button></div>
<form class="ag-form" id="ag_login" role="tabpanel" aria-labelledby="agt_l" onsubmit="return false" novalidate>
<label>Agent code<input name="code" required maxlength="20" autocapitalize="characters" autocomplete="off" placeholder="TRTT-XXXXXX"></label>
<label>Email<input name="email" type="email" required autocomplete="username"></label>
<label>Password<span class="ag-pw"><input name="password" type="password" required autocomplete="current-password"><button type="button" id="ag_eye" aria-label="Show password" aria-pressed="false"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/><path class="sl" d="M4 4l16 16"/></svg></button></span></label>
<label class="ag-keep"><input type="checkbox" name="keep" checked> Save my login on this device</label>
<button class="btn gold" type="submit">Log in</button><p class="ag-msg" role="status"></p>
<p class="ag-lnk"><button type="button" id="ag_new">First login? Create your password</button><button type="button" id="ag_forgot">Forgot password?</button></p></form>
<form class="ag-form" id="ag_reg" role="tabpanel" aria-labelledby="agt_r" onsubmit="return false" hidden novalidate>
<label>Full company name* (as on your certificate)<input name="company" required maxlength="120" autocomplete="organization"></label>
<label>Contact person*<input name="contact_name" required maxlength="120" autocomplete="name"></label>
<label>Mobile*<input name="phone" required maxlength="20" type="tel" autocomplete="tel"></label>
<label>Email*<input name="email" type="email" required maxlength="160" autocomplete="email"></label>
<label>Office address*<textarea name="address" rows="2" required maxlength="300"></textarea></label>
<label>City<input name="city" maxlength="80"></label>
<label>Do you have GST?<select name="has_gst"><option value="false">No</option><option value="true">Yes</option></select></label><label class="ag-gst" hidden>GST number*<input name="gstin" maxlength="15"></label>
<label>Is the company IATA listed?<select name="has_iata"><option value="false">No</option><option value="true">Yes</option></select></label><label class="ag-iata" hidden>IATA number*<input name="iata" maxlength="20"></label>
{DOC_FIELDS}
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn gold" type="submit">Send for approval</button><p class="ag-msg" role="status"></p></form>
<div id="ag_ty" hidden tabindex="-1"><h2>Thank you for registering with The Real Tours and Travels</h2><p>We will get back to you shortly with your agent code, as soon as you are approved.</p><p class="meta">You can log in only after you receive your agent code. For anything urgent, call or WhatsApp {PHONE}.</p></div>
</div></div>

<div id="ag_wait" class="ag-card" hidden><h2 style="margin-top:0" id="ag_wt">Your agent account is on hold</h2><p>Please call or WhatsApp {PHONE} for help.</p><button class="btn outline" type="button" data-out>Log out</button></div>

<div id="ag_in" hidden>
<div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:16px"><div><h2 style="margin:0" id="ag_co">Agent dashboard</h2><p class="meta" style="margin:2px 0 0" id="ag_em"></p></div><button class="btn outline" type="button" data-out>Log out</button></div>
<div class="ag-grid" style="margin-bottom:18px">
<div class="ag-card ag-stat"><b id="w_cash">–</b><span>Agent wallet balance</span></div>
<div class="ag-card ag-stat"><b id="w_com">–</b><span>Commission balance<span id="w_fy"></span></span></div></div>
<p class="meta" id="w_rates" style="margin:-6px 0 16px"></p>
<div class="ag-tabs"><button type="button" class="on" data-t="book">New booking</button><button type="button" data-t="hist">My bookings</button><button type="button" data-t="txn">Wallet transactions</button><button type="button" data-t="rech">Add money</button><button type="button" data-t="brand">My branding</button></div>
<form id="ag_book" class="ag-card ag-form ag-pane" data-p="book" novalidate><h3 style="margin:0">Request a booking at agent net rates</h3>
<div class="ag-row"><label>Service*<select name="service"><option value="flight">Flight</option><option value="hotel">Hotel</option><option value="holiday">Holiday package</option><option value="visa">Visa</option><option value="cruise">Cruise</option><option value="transfer">Transfer / car</option><option value="other">Other</option></select></label>
<label>Travel date<input name="travel_date" type="date"></label></div>
<div class="ag-row"><label>Number of travellers<input name="pax" type="number" min="1" max="500" value="2"></label><label>Client / lead passenger name<input name="client_name" maxlength="120"></label></div>
<label>Details*<textarea name="details" rows="4" maxlength="2000" required placeholder="Route & dates, flight / hotel preference, package name, room type, special requests…"></textarea></label>
<fieldset class="ag-pay"><legend>Pay from</legend>
<label><input type="radio" name="pay_with" value="both" checked><span><b>Wallet + commission together</b><small>Commission is used first, the rest from your wallet</small></span><em id="pw_both"></em></label>
<label><input type="radio" name="pay_with" value="cash"><span><b>Agent wallet only</b><small>Your commission stays for later</small></span><em id="pw_cash"></em></label>
<label><input type="radio" name="pay_with" value="commission"><span><b>Commission only</b><small>Your wallet money stays for later</small></span><em id="pw_com"></em></label></fieldset>
<button class="btn gold" type="submit">Send booking request</button><p class="ag-msg"></p>
<p class="meta" style="margin:0">We reply with the net rate. Once you approve, we confirm the booking and take the amount the way you choose above.</p></form>
<div class="ag-card ag-pane" data-p="hist" hidden><div class="ag-per"><label>From<input type="date" id="bh_f"></label><label>To<input type="date" id="bh_t"></label><button type="button" class="btn gold" id="bh_p">Print booking history</button><button type="button" class="btn outline" id="bh_x">Download for Excel</button></div><p class="pdmsg" id="bh_m" role="status"></p><div style="overflow:auto"><table class="ag-tbl"><thead><tr><th>Ref</th><th>Service</th><th>Details</th><th>Travel</th><th>Net amount</th><th>Commission</th><th>Status</th><th>Documents</th></tr></thead><tbody id="ag_bk"></tbody></table></div></div>
<div class="ag-card ag-pane" data-p="txn" hidden><div class="ag-per"><label>From<input type="date" id="wt_f"></label><label>To<input type="date" id="wt_t"></label><button type="button" class="btn gold" id="wt_p">Print wallet statement</button><button type="button" class="btn outline" id="wt_x">Download for Excel</button></div><p class="pdmsg" id="wt_m" role="status"></p><div style="overflow:auto"><table class="ag-tbl"><thead><tr><th>Date</th><th>Type</th><th>Ref</th><th>Amount</th></tr></thead><tbody id="ag_tx"></tbody></table></div></div>
<div class="ag-card ag-pane" data-p="brand" hidden><h3 style="margin-top:0">Your branding on tickets &amp; vouchers</h3><p class="meta">Everything you download from <b>My bookings</b> – e-tickets, hotel and holiday vouchers – carries only your agency's logo and details below.</p>
<div class="ag-prev" id="ag_prev"></div>
<form id="ag_brand" class="ag-form" novalidate>{BRAND_FIELDS}<button class="btn gold" type="submit">Save branding</button><p class="ag-msg"></p></form></div>
<div class="ag-card ag-pane" data-p="rech" hidden><h3 style="margin-top:0">Add money to your wallet</h3>
<div class="agp"><div class="agp-q" id="agp_q"><b>1. Pay by UPI</b><img id="agp_qr" alt="UPI QR code for your wallet payment" width="220" height="220"><p class="agp-id"><span id="agp_upi"></span><button type="button" class="btn outline" data-cp="agp_upi">Copy</button></p><small>Scan with any UPI app, or copy the UPI ID.</small></div>
<div class="agp-b" id="agp_b" hidden><b>Or pay by bank transfer</b><dl id="agp_bk"></dl><small>Use NEFT, RTGS or IMPS.</small></div></div>
<form class="ag-form" id="ag_rc" novalidate><b>2. Tell us about your payment</b><div class="ag-row"><label>Paid by*<select name="method"><option value="upi">UPI</option><option value="bank">Bank transfer</option></select></label><label>Amount paid (₹)*<input name="amt" type="number" min="1000" max="500000" step="1" inputmode="numeric" required></label></div><label>UTR / UPI reference number*<input name="utr" maxlength="30" autocomplete="off" required placeholder="12 digits, shown in your UPI app"></label><button class="btn gold" type="submit">Send for approval</button><p id="ag_rcm" class="pdmsg" role="status"></p></form>
<p class="meta">We check the payment in our bank account and then add it to your wallet. Wallet money can be used only for bookings with us and cannot be withdrawn as cash. Cards are not accepted for the wallet.</p>
<div id="agp_h" hidden><h3>Your payments</h3><div style="overflow:auto"><table class="ag-tbl"><tbody id="agp_l"></tbody></table></div></div></div>
</div>
</div></section>
<section class="alt" id="ag_more"><div class="wrap" style="max-width:1000px"><h2>What you get as a partner agent</h2>
<ul class="ag-get"><li><b>Agent net rates</b>Holidays, Jain yatras, group tours, flights, hotels, visas and cruises.</li><li><b>Your own dashboard</b>Bookings, wallet and commission in one place.</li><li><b>Your name on documents</b>Tickets and vouchers carry your logo and details.</li></ul>
<p class="meta"><b>How it works:</b> send the form with your documents, our team checks them, and we send you an agent code. You can log in only with that code. Need help? Call or WhatsApp {PHONE}.</p></div></section>
{groupfare.popup(root)}<script src="/js/agentdoc.js?v=1"></script><script src="/js/statement.js?v=2"></script>
<script>
(function(){{
const pick=k=>{{document.querySelectorAll('[data-pick]').forEach(b=>{{const on=b.dataset.pick===k;b.classList.toggle('on',on);b.setAttribute('aria-selected',on);}});['login','reg'].forEach(x=>document.getElementById('ag_'+x).hidden=x!==k);document.getElementById('ag_ty').hidden=true;}};
document.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>pick(b.dataset.pick));
if(location.hash==='#register')pick('reg');
const $=s=>document.querySelector(s),E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);

const inr=n=>(n<0?'−':'')+'₹'+Math.abs(Number(n||0)).toLocaleString('en-IN',{{maximumFractionDigits:2}});
const show=id=>{{['#ag_load','#ag_out','#ag_wait','#ag_in'].forEach(x=>$(x).hidden=x!==id);$('#ag_more').hidden=id!=='#ag_out';}};
try{{if(Object.keys(localStorage).some(k=>/^sb-.*auth-token/.test(k)))show('#ag_load');}}catch(_){{}}
const SV=[['flight','Flights'],['hotel','Hotels'],['holiday','Holiday packages'],['visa','Visa'],['cruise','Cruise'],['transfer','Transfers'],['other','Other']],PF=b=>'<br><small>'+[Number(b.paid_cash)?'Wallet '+inr(b.paid_cash):'',Number(b.paid_commission)?'Commission '+inr(b.paid_commission):''].filter(Boolean).join(' + ')+'</small>',KN={{recharge:'Money added',booking:'Booking',refund:'Refund',adjust:'Adjustment',commission:'Commission',commission_reversal:'Commission taken back'}};
const msg=(f,t,k)=>{{const m=f.querySelector('.ag-msg');m.textContent=t;m.className='ag-msg'+(k?' '+k:'');}};
const mail=(s,t)=>{{try{{fetch('https://formsubmit.co/ajax/enquiry@therealtoursandtravels.com',{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify({{_subject:s,message:t,_template:'table',_captcha:'false',source:location.href}})}}).catch(()=>{{}});}}catch(_){{}}}};
const DN={{pan:'PAN card',gst:'GST certificate',iata:'IATA certificate',business:'Company proof',travel:'Travel agent proof',board:'Shop board photo'}};
const need=a=>['pan'].concat(a.has_gst?['gst']:[],a.has_iata?['iata']:[],['business','travel','board']);
const docsFor=(f,a,have)=>f.querySelectorAll('[data-doc]').forEach(l=>{{const k=l.dataset.doc;l.hidden=!need(a).includes(k)||have.includes(k);}});
const badFile=x=>x.size>5242880?'is over 5 MB. Please choose a smaller file.':!/\\.(pdf|jpe?g|png|webp|heic|heif)$/i.test(x.name)?'must be a PDF or a photo.':'';
const docErr=(f,a,have)=>{{for(const k of Object.keys(DN)){{const l=f.querySelector('[data-doc='+k+']'),x=l.querySelector('input').files[0];if(l.hidden)continue;if(!x&&need(a).includes(k)&&!have.includes(k))return 'Please add your '+DN[k]+'.';if(x&&badFile(x))return DN[k]+' '+badFile(x);}}return '';}};
const tog=f=>{{if(f.d_business)docsFor(f,{{has_gst:f.has_gst.value==='true',has_iata:f.has_iata.value==='true'}},[]);f.querySelector('.ag-gst').hidden=f.has_gst.value!=='true';f.querySelector('.ag-iata').hidden=f.has_iata.value!=='true';}};
document.querySelectorAll('#ag_reg,#ag_brand').forEach(f=>{{['has_gst','has_iata'].forEach(n=>f[n].addEventListener('change',()=>tog(f)));tog(f);}});
const KEYS=['company','contact_name','phone','email','address','city','website','gstin','iata','pan','other_reg','brand_tagline'];
const fill=(f,a)=>{{KEYS.forEach(k=>{{if(f[k])f[k].value=a[k]||'';}});f.has_gst.value=a.has_gst?'true':'false';f.has_iata.value=a.has_iata?'true':'false';tog(f);}};
const collect=f=>{{const o={{}};KEYS.forEach(k=>o[k]=f[k].value.trim());o.has_gst=f.has_gst.value==='true';o.has_iata=f.has_iata.value==='true';return o;}};
const sent=[];
const check=o=>o.company.length<2||o.contact_name.length<2?'Please enter the agency and contact person name.':o.phone.replace(/\\D/g,'').length<10?'Please enter a valid mobile number.':!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(o.email)?'Please enter a valid email.':o.has_gst&&!/^[0-9A-Z]{{15}}$/i.test(o.gstin)?'Please enter your 15-character GSTIN.':o.has_iata&&o.iata.length<5?'Please enter your IATA number.':'';
window.rttClient().then(async c=>{{
 let U=null,A=null;
 async function logo(f){{const x=f.logo.files[0];if(!x)return undefined;if(x.size>1048576)throw new Error('Logo must be under 1 MB.');const ext=(x.type.split('/')[1]||'png').replace('jpeg','jpg');const path=U.id+'/logo-'+Date.now()+'.'+ext;
  const {{error}}=await c.storage.from('agent-logos').upload(path,x,{{contentType:x.type,upsert:false}});if(error)throw new Error('Logo upload failed – please try a smaller PNG or JPG.');return path;}}
 async function sendDocs(f,id){{const bad=[];for(const k of Object.keys(DN)){{const l=f.querySelector('[data-doc='+k+']'),x=l.querySelector('input').files[0];if(!x||l.hidden||sent.includes(k))continue;
   const ext=x.name.split('.').pop().toLowerCase(),t={{pdf:'application/pdf',jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',webp:'image/webp',heic:'image/heic',heif:'image/heif'}}[ext];
   const {{error}}=await c.storage.from('agent-kyc').upload(id+'/'+k+'-'+Date.now()+'.'+ext,x,{{contentType:t,upsert:false}});if(error)bad.push(DN[k]);else sent.push(k);}}return bad;}}
 async function render(){{
  const {{data:{{session}}}}=await c.auth.getSession();U=session&&session.user;
  if(!U)return show('#ag_out');
  // "Save my login" was off: a new visit starts logged out
  let one=false;try{{one=!!localStorage.getItem('rtt_agent_once')&&!sessionStorage.getItem('rtt_agent_tab')}}catch(_){{}}
  if(one){{await c.auth.signOut();U=null;return show('#ag_out');}}
  const {{data}}=await c.from('agents').select('*').eq('user_id',U.id).maybeSingle();A=data;
  if(!A)return show('#ag_out');
  if(A.status!=='approved')return show('#ag_wait');
  $('#ag_co').textContent=A.company;$('#ag_em').textContent='Agent code '+A.agent_code+' · '+A.contact_name+' · '+A.email;show('#ag_in');load();
 }}
 let BK=[],DB_={{}},TX=[];
 const pr=k=>[$('#'+k+'_f').value,$('#'+k+'_t').value],bIn=()=>BK.filter(b=>rttDoc.inside(b.created_at,...pr('bh'))),SN={{new:'Received'}},pm=(k,t,e)=>{{const m=$('#'+k+'_m');m.className='pdmsg'+(e?' err':'');m.textContent=t;}},POP='Please allow pop-ups for this website, then try again.',cap=x=>{{x=String(x||'');return x.charAt(0).toUpperCase()+x.slice(1);}},bst=b=>SN[b.status]||cap(b.status);
 function drawBk(){{const L=bIn(),D=DB_;
  $('#ag_bk').innerHTML=L.length?L.map(b=>'<tr><td>AB-'+b.id.slice(0,6).toUpperCase()+'</td><td>'+E(b.service)+'</td><td>'+E(b.details).slice(0,160)+(b.client_name?'<br><small>'+E(b.client_name)+'</small>':'')+'</td><td>'+E(b.travel_date||'')+'</td><td>'+(b.net_amount?inr(b.net_amount):'–')+(b.paid_from?PF(b):'')+(b.refund_amount!=null?'<br><small>Refund '+inr(b.refund_amount)+'</small>':'')+'</td><td>'+(Number(b.commission_amount)?inr(b.commission_amount):'–')+'</td><td>'+E(b.status==='new'?'Received':b.status)+'</td><td>'+((D[b.id]||[]).map(d=>'<button type="button" class="btn outline" style="padding:6px 12px;font-size:13px;margin:2px 0" data-doc="'+d.id+'">⬇ '+E(d.title).slice(0,40)+'</button>').join('<br>')||'–')+'</td></tr>').join(''):'<tr><td colspan="8" class="meta">'+(BK.length?'Nothing in these dates.':'No bookings yet.')+'</td></tr>';
  document.querySelectorAll('[data-doc]').forEach(x=>x.onclick=()=>{{const d=window.__agD.find(y=>y.id===x.dataset.doc);if(d)rttAgentDoc(A,d);}});
 }}
 function drawTx(){{const L=TX.filter(t=>rttDoc.inside(t.created_at,...pr('wt'))).slice(0,300);
  $('#ag_tx').innerHTML=L.length?L.map(t=>'<tr><td>'+new Date(t.created_at).toLocaleDateString('en-IN',{{dateStyle:'medium'}})+'</td><td>'+E(KN[t.kind]||t.kind)+(t.note?'<br><small>'+E(t.note)+'</small>':'')+'<br><small><b>'+(t.wallet==='commission'?'Commission balance':'Wallet')+'</b></small></td><td>'+E(t.ref||'')+'</td><td class="'+(t.amount<0?'neg':'pos')+'">'+inr(t.amount)+'</td></tr>').join(''):'<tr><td colspan="4" class="meta">No transactions yet.</td></tr>';
 }}
 $('#bh_f').onchange=$('#bh_t').onchange=drawBk;$('#wt_f').onchange=$('#wt_t').onchange=drawTx;
 const aL=()=>[A.company+(A.agent_code?' ('+A.agent_code+')':''),A.has_gst&&A.gstin?'GSTIN '+A.gstin:'',A.phone];
 $('#bh_p').onclick=()=>{{const w=rttDoc.open();if(!w)return pm('bh',POP,1);const L=bIn(),n=x=>Number(x||0),live=L.filter(b=>n(b.net_amount)&&b.status!=='cancelled');w.fill({{title:'Agent booking history',lines:[...aL(),rttDoc.period(...pr('bh'))],sections:[{{title:'Bookings',num:[6,7],cols:['Date','Reference','Service','Client and details','Travel date','Status','Net amount','Commission'],rows:L.map(b=>[rttDoc.day(b.created_at),'AB-'+b.id.slice(0,6).toUpperCase(),cap(b.service),(b.client_name?b.client_name+': ':'')+String(b.details||'').slice(0,220),rttDoc.day(b.travel_date),bst(b)+(b.refund_amount!=null?' (refund '+rttDoc.inr(b.refund_amount)+')':''),b.net_amount?rttDoc.inr(b.net_amount):'',n(b.commission_amount)?rttDoc.inr(b.commission_amount):'']),foot:live.length?[['','','','','','Total, without cancelled',rttDoc.inr(live.reduce((a,b)=>a+n(b.net_amount),0)),rttDoc.inr(live.reduce((a,b)=>a+n(b.commission_amount),0))]]:null}}],note:'This is a booking summary, not a tax invoice.'}});}};
 $('#bh_x').onclick=()=>{{const L=bIn();if(!L.length)return pm('bh','Nothing in these dates to download.',1);rttDoc.csv('My agent bookings.csv',[['Date','Reference','Service','Client','Details','Travel date','Status','Net amount','Commission','Refund'],...L.map(b=>[rttDoc.day(b.created_at),'AB-'+b.id.slice(0,6).toUpperCase(),cap(b.service),b.client_name,b.details,rttDoc.day(b.travel_date),bst(b),b.net_amount,b.commission_amount,b.refund_amount])]);pm('bh','Downloaded.');}};
 const led=w=>{{const [f,t]=pr('wt'),all=TX.filter(x=>(x.wallet==='commission')===(w==='commission')).slice().sort((a,b)=>a.created_at.localeCompare(b.created_at));let bal=0;const rows=[];all.forEach(x=>{{const a=Number(x.amount);if(f&&new Date(x.created_at)<new Date(f+'T00:00:00')){{bal+=a;return;}}if(!rttDoc.inside(x.created_at,f,t))return;rows.push([x,a]);}});const open=bal;return {{open,rows:rows.map(([x,a])=>{{bal+=a;return [rttDoc.day(x.created_at),(KN[x.kind]||x.kind)+(x.note?': '+x.note:''),x.ref||'',a,bal];}}),close:bal}};}};
 const wS=(title,w)=>{{const l=led(w),i=rttDoc.inr,sm=g=>l.rows.reduce((a,r)=>a+(g(r[3])?Math.abs(r[3]):0),0);return {{title,num:[3,4,5],cols:['Date','Details','Reference','Money in','Money out','Balance'],rows:[['','Opening balance','','','',i(l.open)],...l.rows.map(r=>[r[0],r[1],r[2],r[3]>0?i(r[3]):'',r[3]<0?i(-r[3]):'',i(r[4])])],foot:[['','Closing balance','',i(sm(x=>x>0)),i(sm(x=>x<0)),i(l.close)]]}};}};
 $('#wt_p').onclick=()=>{{const w=rttDoc.open();if(!w)return pm('wt',POP,1);w.fill({{title:'Agent wallet statement',lines:[...aL(),rttDoc.period(...pr('wt'))],sections:[wS('Wallet money','cash'),wS('Commission balance','commission')],note:'Payments still being checked are not included.'}});}};
 $('#wt_x').onclick=()=>{{const a=led('cash').rows.map(r=>['Wallet money',...r]),b=led('commission').rows.map(r=>['Commission',...r]);if(!a.length&&!b.length)return pm('wt','Nothing in these dates to download.',1);rttDoc.csv('My agent wallet.csv',[['Balance type','Date','Details','Reference','Amount','Balance after'],...a,...b]);pm('wt','Downloaded.');}};
 async function load(){{
  const {{data:w}}=await c.rpc('agent_wallets');if(w){{$('#w_cash').textContent=inr(w.cash);$('#w_com').textContent=inr(w.commission);$('#w_fy').textContent=' · earned this financial year '+inr(w.commission_fy);$('#pw_both').textContent=inr(Number(w.cash)+Number(w.commission));$('#pw_cash').textContent=inr(w.cash);$('#pw_com').textContent=inr(w.commission);}}
  // agents cannot read the rates for now (database rule), so no percentage is shown
  const {{data:rt}}=await c.from('agent_commission_rates').select('*');const rl=!(rt||[]).length?[]:Number(A.commission_pct)?[Number(A.commission_pct)+'% on every service']:SV.map(([k,n])=>{{const x=(rt||[]).find(y=>y.service===k);return x&&Number(x.value)?n+' '+(x.kind==='pct'?Number(x.value)+'%':inr(x.value)):''}}).filter(Boolean);
  $('#w_rates').textContent=rl.length?'Your commission: '+rl.join(' · ')+'. It is added to your commission balance as soon as the booking is confirmed, and you can use it for any booking with us.':'';
  fill($('#ag_brand'),A);$('#ag_prev').innerHTML=rttAgentHeader(A);
  const {{data:docs}}=await c.from('agent_documents').select('*').order('created_at');const D={{}};(docs||[]).forEach(d=>(D[d.booking_id]=D[d.booking_id]||[]).push(d));window.__agD=docs||[];
  const {{data:bk}}=await c.from('agent_bookings').select('*').order('created_at',{{ascending:false}}).limit(1000);
  BK=bk||[];DB_=D;drawBk();
  const tx=[];for(let k=0;k<20;k++){{const {{data}}=await c.from('agent_wallet_ledger').select('*').eq('agent_id',A.user_id).order('created_at',{{ascending:false}}).order('id').range(k*1000,k*1000+999);tx.push(...(data||[]));if((data||[]).length<1000)break;}}
  const {{data:pd}}=await c.from('agent_pay_details').select('*').maybeSingle();if(pd){{$('#agp_q').hidden=!pd.upi_id;if(pd.upi_id){{$('#agp_upi').textContent=pd.upi_id;if(/^data:image[/]/.test(pd.qr||''))$('#agp_qr').src=pd.qr;else $('#agp_qr').hidden=true;}}$('#agp_b').hidden=!pd.account_no;$('#agp_bk').innerHTML=[['Name',pd.payee],['Bank',pd.bank],['Branch',pd.branch],['Account no.',pd.account_no,'agp_ac'],['IFSC',pd.ifsc,'agp_if'],['Type',pd.account_type]].filter(x=>x[1]).map(x=>'<dt>'+x[0]+'</dt><dd><span'+(x[2]?' id="'+x[2]+'"':'')+'>'+E(x[1])+'</span>'+(x[2]?'<button type="button" class="btn outline" data-cp="'+x[2]+'">Copy</button>':'')+'</dd>').join('');}}
  const {{data:tp}}=await c.from('agent_topup_requests').select('*').order('created_at',{{ascending:false}}).limit(20);$('#agp_h').hidden=!(tp||[]).length;$('#agp_l').innerHTML=(tp||[]).map(t=>'<tr><td>'+new Date(t.created_at).toLocaleDateString('en-IN',{{dateStyle:'medium'}})+'<br><small>'+E(t.utr)+'</small></td><td><b>'+inr(t.credited||t.amount)+'</b></td><td>'+({{pending:'Being checked',approved:'Added to wallet',rejected:'Not accepted'}})[t.status]+(t.note?'<br><small>'+E(t.note)+'</small>':'')+'</td></tr>').join('');
  TX=tx;drawTx();
 }}
 document.querySelectorAll('.ag-tabs button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.ag-tabs button').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.ag-pane').forEach(p=>p.hidden=p.dataset.p!==b.dataset.t);}});
 document.querySelectorAll('[data-out]').forEach(b=>b.onclick=async()=>{{await c.auth.signOut();LF.password.value='';render();}});
 const LF=$('#ag_login'),lv=()=>({{code:LF.code.value.trim().toUpperCase(),email:LF.email.value.trim(),pw:LF.password.value}});
 let busy=false;
 // saved login: agent code and email only. The password is kept by the phone's or browser's own password saver.
 const st={{get:k=>{{try{{return localStorage.getItem(k)}}catch(_){{return null}}}},set:(k,v)=>{{try{{v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}}catch(_){{}}}}}};
 try{{const v=JSON.parse(st.get('rtt_agent_login')||'null');if(v){{if(!LF.code.value)LF.code.value=v.code||'';if(!LF.email.value)LF.email.value=v.email||'';}}if(st.get('rtt_agent_once'))LF.keep.checked=false;}}catch(_){{}}
 const keep=v=>{{const k=LF.keep.checked;st.set('rtt_agent_login',k?JSON.stringify({{code:v.code,email:v.email}}):null);st.set('rtt_agent_once',k?null:'1');try{{sessionStorage.setItem('rtt_agent_tab','1')}}catch(_){{}}}};
 $('#ag_eye').onclick=()=>{{const p=LF.password,on=p.type==='password',b=$('#ag_eye');p.type=on?'text':'password';b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',on?'Hide password':'Show password');p.focus();}};
 LF.addEventListener('submit',async e=>{{e.preventDefault();const f=LF,v=lv();if(!v.code)return msg(f,'Please enter your agent code. You get it from us after approval.','err');if(!v.email||!v.pw)return msg(f,'Please enter your email and password.','err');
  msg(f,'Logging in…');busy=true;const {{error}}=await c.auth.signInWithPassword({{email:v.email,password:v.pw}});
  if(error){{busy=false;return msg(f,/confirm/i.test(error.message)?'Please open the link we emailed you first, then log in.':error.status===429?'Too many attempts. Please wait a minute and try again.':'Wrong email or password. First time here? Create your password below.','err');}}
  const {{data:ok}}=await c.rpc('agent_claim',{{p_code:v.code}});if(!ok)await c.auth.signOut();busy=false;
  if(!ok){{show('#ag_out');return msg(f,'This agent code does not match this email, or it is not approved yet.','err');}}keep(v);if(LF.password.type==='text')$('#ag_eye').click();render();}});
 $('#ag_new').onclick=async()=>{{const f=LF,v=lv();if(!v.code||!v.email)return msg(f,'Enter your agent code and email above, choose a password, then tap here again.','err');if(v.pw.length<8)return msg(f,'Choose a password of 8 characters or more, then tap here again.','err');
  msg(f,'Checking…');const {{data:ok}}=await c.rpc('agent_code_check',{{p_email:v.email,p_code:v.code}});if(!ok)return msg(f,'This agent code does not match this email, or it is not approved yet.','err');
  busy=true;const {{data,error}}=await c.auth.signUp({{email:v.email,password:v.pw,options:{{emailRedirectTo:location.origin+'/agent/'}}}});
  if(error){{busy=false;return msg(f,/registered|exists/i.test(error.message)?'This email already has a password. Log in with it, or tap Forgot password.':error.status===429?'Too many attempts. Please wait a few minutes.':'Could not create the password. Please try again.','err');}}
  if(data.user&&Array.isArray(data.user.identities)&&!data.user.identities.length){{busy=false;return msg(f,'This email already has a password. Log in with it, or tap Forgot password.','err');}}
  keep(v);if(data.session){{await c.rpc('agent_claim',{{p_code:v.code}});busy=false;return render();}}busy=false;msg(f,'We have emailed you a link. Open it, then log in here with your agent code.','ok');}};
 $('#ag_forgot').onclick=async()=>{{const f=LF,v=lv();if(!v.email)return msg(f,'Enter your email above, then tap Forgot password.','err');const {{error}}=await c.auth.resetPasswordForEmail(v.email,{{redirectTo:location.origin+'/account/'}});msg(f,error?'Could not send the link. Please wait a few minutes and try again.':'If this email has a login, we have sent a link to set a new password. Then come back here to log in.',error?'err':'ok');}};
 let APP=null;
 $('#ag_reg').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target,o={{}};['company','contact_name','phone','email','address','city','gstin','iata'].forEach(k=>o[k]=f[k].value.trim());o.has_gst=f.has_gst.value==='true';o.has_iata=f.has_iata.value==='true';
  const er=check(o)||(o.address.length<5?'Please enter your office address.':'')||docErr(f,o,[]);if(er)return msg(f,er,'err');
  if(f.company_website.value)return;const sb=f.querySelector('[type=submit]');sb.disabled=true;msg(f,'Sending…');
  if(!APP){{const {{data,error}}=await c.rpc('agent_apply',{{p:o}});if(error||!data){{sb.disabled=false;return msg(f,/too many/.test(error&&error.message)?'We already have your request. Please wait for our call or WhatsApp {PHONE}.':'Could not send. Please try again or WhatsApp {PHONE}.','err');}}APP=data;}}
  msg(f,'Uploading your documents. Please keep this page open…');const bad=await sendDocs(f,APP);sb.disabled=false;
  if(bad.length)return msg(f,'Could not upload: '+bad.join(', ')+'. Please press Send again.','err');
  mail('New travel agent request – '+o.company,Object.entries(o).map(([k,x])=>k+': '+(x===true?'Yes':x===false?'No':(x||''))).join('\\n')+'\\n\\nCheck the documents and approve in Office Admin → Agents.');
  APP=null;sent.length=0;f.reset();tog(f);msg(f,'');f.hidden=true;document.querySelectorAll('[data-pick]').forEach(b=>b.classList.remove('on'));const t=$('#ag_ty');t.hidden=false;scrollTo(0,0);t.focus({{preventScroll:true}});}});
 $('#ag_brand').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;const o=collect(f);const err=check(o);if(err)return msg(f,err,'err');msg(f,'Saving…');
  try{{const lp=await logo(f);if(lp)o.logo_path=lp;}}catch(x){{return msg(f,x.message,'err');}}
  const {{error}}=await c.rpc('agent_update_branding',{{p:o}});if(error)return msg(f,'Could not save. Please try again.','err');f.logo.value='';
  const {{data}}=await c.from('agents').select('*').eq('user_id',U.id).maybeSingle();if(data)A=data;$('#ag_prev').innerHTML=rttAgentHeader(A);$('#ag_co').textContent=A.company;msg(f,'✅ Branding saved.','ok');}});
 $('#ag_book').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;const d=f.details.value.trim();if(d.length<3)return msg(f,'Please add the booking details.','err');
  const row={{service:f.service.value,details:d,travel_date:f.travel_date.value||null,pax:parseInt(f.pax.value)||null,client_name:f.client_name.value.trim()||null,pay_with:f.pay_with.value}};
  msg(f,'Sending…');const {{data,error}}=await c.from('agent_bookings').insert(row).select('id').single();if(error)return msg(f,'Could not send. Please try again.','err');
  const ref='AB-'+data.id.slice(0,6).toUpperCase();mail('Agent booking request '+ref+' – '+A.company,'Agent: '+A.company+' ('+A.phone+')\\nService: '+row.service+'\\nTravel: '+(row.travel_date||'')+'\\nPax: '+(row.pax||'')+'\\nClient: '+(row.client_name||'')+'\\nPay from: '+{{both:'Wallet + commission together',cash:'Agent wallet only',commission:'Commission only'}}[row.pay_with]+'\\n'+d);
  f.reset();msg(f,'✅ Request '+ref+' received – we will reply with the net rate shortly.','ok');load();}});
 $('#ag_rc').method.onchange=e=>{{$('#ag_rc').utr.placeholder=e.target.value==='upi'?'12 digits, shown in your UPI app':'UTR number from your bank';}};
 document.querySelectorAll('.agp').forEach(x=>x.addEventListener('click',async e=>{{const b=e.target.closest('[data-cp]');if(!b)return;try{{await navigator.clipboard.writeText(document.getElementById(b.dataset.cp).textContent);b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1500);}}catch(_){{b.textContent='Press and hold to copy';}}}}));
 $('#ag_rc').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target,b=f.querySelector('button'),m=$('#ag_rcm'),say=(t,k)=>{{m.className='pdmsg'+(k?' err':'');m.textContent=t;}},a=Math.round(Number(f.amt.value)||0),u=f.utr.value.toUpperCase().replace(/[^A-Z0-9]/g,'');if(a<1000||a>500000)return say('Enter an amount between ₹1,000 and ₹5,00,000.',1);if(f.method.value==='upi'?!/^\\d{{12}}$/.test(u):!/^[A-Z0-9]{{10,30}}$/.test(u))return say(f.method.value==='upi'?'Check the UPI reference number. It has 12 digits.':'Check the UTR number from your bank.',1);
  b.disabled=true;const {{error}}=await c.rpc('agent_topup_request',{{p_amount:a,p_method:f.method.value,p_utr:u}});b.disabled=false;if(error)return say(error.message.charAt(0).toUpperCase()+error.message.slice(1)+'.',1);
  mail('Agent wallet payment to check: '+inr(a)+' – '+A.company,'Agent: '+A.company+' ('+A.agent_code+', '+A.phone+')\\nAmount: '+inr(a)+'\\nPaid by: '+(f.method.value==='upi'?'UPI':'Bank transfer')+'\\nReference: '+u+'\\n\\nCheck the money in the bank account first. Then open Admin > Agents > Wallet payments and approve.');
  f.reset();say('Received. We will add '+inr(a)+' to your wallet after checking our bank account.');load();}});
 c.auth.onAuthStateChange(()=>{{if(!busy)setTimeout(render,0);}});render();
}}).catch(()=>{{show('#ag_load');$('#ag_load').textContent='Could not load. Please refresh the page.';}});
}})();
</script>"""


# --- admin drawer -------------------------------------------------------
ADMIN_BTN = '<button class="btn o s" id="btnAgents" hidden>🤝 Agents</button>'
ADMIN_HTML = r"""<div class="drawer" id="agDrawer" hidden><div class="panel" style="width:min(820px,100%)"><style>#tpRows label,#pdBox label{display:grid;gap:4px;flex:1 1 220px}#tpRows input,#pdBox input{width:100%}</style>
<div style="display:flex;justify-content:space-between;align-items:center"><h2>🤝 B2B travel agents</h2><button class="btn o s" id="agClose">Close</button></div>
<p class="msg">Check the documents, approve, then send the agent code. An agent can log in only with that code.</p>
<h3>Wallet payments to check</h3><p class="msg">Open your bank app first. Approve only when you can see the money and the same reference number there. Never approve from a screenshot.</p><div id="tpRows"></div><p class="msg" id="tpMsg"></p>
<details class="card" id="pdBox"><summary><b>Our payment details shown to agents</b></summary><div class="rwf" style="margin-top:10px"><label>Name<input id="pd_payee"></label><label>UPI ID<input id="pd_upi_id"></label><label>Bank<input id="pd_bank"></label><label>Branch<input id="pd_branch"></label><label>IFSC<input id="pd_ifsc"></label><label>Account type<input id="pd_account_type"></label><label>Account number<input id="pd_account_no" inputmode="numeric" autocomplete="off" placeholder="Empty = bank transfer is hidden"></label></div><button class="btn" id="pdS" style="margin-top:8px">Save payment details</button><p class="msg" id="pdM"></p></details>
<h3>New requests</h3><div style="overflow:auto"><table><thead><tr><th>Company</th><th>Contact</th><th>Status</th><th>Code</th><th></th></tr></thead><tbody id="apRows"></tbody></table></div>
<div id="apEdit" hidden class="card" style="margin-top:14px"><h3 style="margin-top:0" id="apT"></h3><div class="kv" id="apKv"></div><h3>Documents</h3><div id="apDocs"></div>
<div class="rwf"><label>Special commission % for this agent (0 = standard rates)<input id="apCom" type="number" min="0" max="50" step="0.5"></label></div>
<label>Notes (only for us)<textarea id="apNotes" maxlength="500"></textarea></label>
<div class="rwf" style="margin-top:8px"><button class="btn" id="apYes">Approve and create agent code</button><button class="btn o" id="apNo">Reject</button></div><p class="msg" id="apMsg"></p><div id="apSend"></div></div>
<h3>Standard commission for all agents</h3><div class="rwf" id="cmR"></div><button class="btn" id="cmS" style="margin-top:8px">Save commission rates</button><p class="msg" id="cmM"></p>
<h3>Agents who log in</h3><div style="overflow:auto"><table><thead><tr><th>Agency</th><th>Contact</th><th>Status</th><th>Comm.</th><th>Wallet</th><th></th></tr></thead><tbody id="agRows"></tbody></table></div>
<div id="agEdit" hidden class="card" style="margin-top:14px"><h3 style="margin-top:0" id="agEt"></h3><div class="kv" id="agKv"></div>
<h3>Documents</h3><div id="agDocs"></div>
<div class="rwf"><select id="agSt"><option value="pending">pending</option><option value="approved">approved</option><option value="rejected">rejected</option><option value="suspended">suspended</option></select>
<input id="agCom" type="number" min="0" max="50" step="0.5" title="Special commission % for this agent. 0 = standard rates" placeholder="Special commission % (0 = standard)"></div>
<label>Notes<textarea id="agNotes" maxlength="500"></textarea></label><button class="btn" id="agSave" style="margin-top:8px">Save agent</button>
<h3>Wallet entry</h3><div class="rwf"><select id="agWk"><option value="recharge">Recharge (+)</option><option value="refund">Refund (+)</option><option value="adjust">Wallet adjustment (+/−)</option><option value="com">Commission adjustment (+/−)</option></select>
<input id="agWa" type="number" step="0.01" placeholder="Amount ₹"><input id="agWr" placeholder="Ref (UTR number)"><input id="agWn" placeholder="Note"></div>
<button class="btn" id="agWadd" style="margin-top:8px">Add entry</button><p class="msg" id="agMsg"></p>
<h3>Booking requests</h3><div id="agBk"></div></div></div></div>"""

ADMIN_JS = r"""<script src="/js/agentdoc.js?v=1"></script><script>
(function(){
const $=s=>document.querySelector(s),E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const inr=n=>'₹'+Number(n||0).toLocaleString('en-IN',{maximumFractionDigits:2});
const btn=$('#btnAgents');if(!btn)return;
const wait=setInterval(()=>{if(!$('#vApp').hidden){btn.hidden=false;clearInterval(wait);}},800);
let C=null,cur=null;
async function client(){if(!C)C=await window.rttAdminClient();return C;}
const DN={pan:'PAN card',gst:'GST certificate',iata:'IATA certificate',business:'Company proof',travel:'Travel agent proof',board:'Shop board photo'};
async function kyc(id,a){const c=await client(),{data:kf,error}=await c.storage.from('agent-kyc').list(id,{limit:50});if(error)return{h:'<p class="msg err">Could not load the documents.</p>',m:''};
 const got=kf.map(f=>f.name.split('-')[0]),m=['pan'].concat(a.has_gst?['gst']:[],a.has_iata?['iata']:[],['business','travel','board']).filter(k=>!got.includes(k)).map(k=>DN[k]).join(', ');let h='';
 for(const f of kf){const {data:u}=await c.storage.from('agent-kyc').createSignedUrl(id+'/'+f.name,3600);if(u)h+='<a class="btn o s" style="margin:4px 6px 4px 0" target="_blank" rel="noopener" href="'+E(u.signedUrl)+'">📎 '+E(DN[f.name.split('-')[0]]||f.name)+'</a>';}
 return{h:h+(m?'<p class="msg err">Missing: '+E(m)+'</p>':''),m};}
let ap=null;
async function apps(){const c=await client(),{data}=await c.from('agent_applications').select('*').is('claimed_by',null).order('created_at',{ascending:false}).limit(200);const R=(data||[]).sort((a,b)=>(a.status!=='pending')-(b.status!=='pending'));
 $('#apRows').innerHTML=R.length?R.map(a=>'<tr class="r" data-ap="'+a.id+'"><td><b>'+E(a.company)+'</b><br><small>'+E(a.city||'')+' · '+new Date(a.created_at).toLocaleDateString('en-IN')+'</small></td><td>'+E(a.contact_name)+'<br><small>'+E(a.phone)+'</small></td><td><span class="st '+(a.status==='approved'?'confirmed':a.status==='pending'?'new':'cancelled')+'">'+a.status+'</span></td><td>'+E(a.agent_code||'–')+'</td><td>›</td></tr>').join(''):'<tr><td colspan="5" class="empty">No requests.</td></tr>';
 document.querySelectorAll('[data-ap]').forEach(r=>r.onclick=()=>apOpen(R.find(x=>x.id===r.dataset.ap)));return R;}
async function apOpen(a){ap=a;$('#apEdit').hidden=false;$('#apT').textContent=a.company;$('#apMsg').textContent='';a._w=false;
 $('#apKv').innerHTML=[['Contact',a.contact_name],['Mobile',a.phone],['Email',a.email],['Address',a.address],['City',a.city],['GST',a.has_gst?'Yes – '+a.gstin:'No'],['IATA',a.has_iata?'Yes – '+a.iata:'No'],['Sent on',new Date(a.created_at).toLocaleString('en-IN')]].map(([k,v])=>'<dt>'+k+'</dt><dd>'+E(v||'–')+'</dd>').join('');
 $('#apCom').value=a.commission_pct;$('#apNotes').value=a.admin_notes||'';$('#apDocs').textContent='Loading…';apCode(a);
 const d=await kyc(a.id,a);if(ap!==a)return;a._m=d.m;$('#apDocs').innerHTML=d.h;}
function apCode(a){$('#apYes').textContent=a.status==='approved'?'Save':'Approve and create agent code';if(a.status!=='approved'){$('#apSend').innerHTML='';return;}
 const t='Dear '+a.contact_name+',\n\nYour agent registration with The Real Tours and Travels is approved.\n\nAgent code: '+a.agent_code+'\nLogin: https://www.therealtoursandtravels.com/agent/\n\nOn your first login, enter this code with your email ('+a.email+'), choose a password and tap "First login? Create your password".\n\nThe Real Tours and Travels\n9843121212',d=a.phone.replace(/\D/g,''),n=d.length===10?'91'+d:d.replace(/^0+/,'');
 $('#apSend').innerHTML='<p><b>Agent code: '+E(a.agent_code)+'</b></p><a class="btn" target="_blank" rel="noopener" href="https://wa.me/'+n+'?text='+encodeURIComponent(t)+'">Send code on WhatsApp</a> <a class="btn o" href="mailto:'+E(a.email)+'?subject='+encodeURIComponent('Your agent code – The Real Tours and Travels')+'&body='+encodeURIComponent(t)+'">Send code by email</a>';}
async function decide(st){const a=ap,m=$('#apMsg');if(st==='approved'&&a.status!=='approved'&&a._m!==''&&!a._w){a._w=a._m!==undefined;m.className='msg err';m.textContent=a._m===undefined?'Documents are still loading. Please check them first.':'Missing: '+a._m+'. Press Approve again to approve anyway.';return;}
 const c=await client(),{error}=await c.rpc('admin_agent_decide',{p_id:a.id,p_status:st,p_commission:parseFloat($('#apCom').value)||0,p_credit_limit:0,p_notes:$('#apNotes').value});
 if(error){m.className='msg err';m.textContent=error.message;return;}const R=await apps(),n=R.find(x=>x.id===a.id);if(n){await apOpen(n);$('#apMsg').className='msg';$('#apMsg').textContent=st==='approved'?'Approved. Now send the code to the agent.':'Rejected. They cannot log in.';}}
$('#apYes').onclick=()=>decide('approved');$('#apNo').onclick=()=>decide('rejected');
const SV=[['flight','Flights'],['hotel','Hotels'],['holiday','Holiday packages'],['visa','Visa'],['cruise','Cruise'],['transfer','Transfers'],['other','Other']];let RT={};
async function rates(){const c=await client();const {data}=await c.from('agent_commission_rates').select('*');RT={};(data||[]).forEach(x=>RT[x.service]=x);
 $('#cmR').innerHTML=SV.map(([k,n])=>{const x=RT[k]||{kind:'pct',value:0};return '<label>'+n+'<span style="display:flex;gap:4px"><input type="number" min="0" step="0.01" style="width:90px" data-rv="'+k+'" value="'+Number(x.value)+'"><select data-rk="'+k+'"><option value="pct"'+(x.kind==='pct'?' selected':'')+'>%</option><option value="flat"'+(x.kind==='flat'?' selected':'')+'>₹ fixed</option></select></span></label>';}).join('');}
$('#cmS').onclick=async()=>{const c=await client(),m=$('#cmM');let bad='';for(const [k,n] of SV){const v=parseFloat(document.querySelector('[data-rv="'+k+'"]').value)||0,t=document.querySelector('[data-rk="'+k+'"]').value;if(v<0||(t==='pct'&&v>50)){bad=n+': enter a % between 0 and 50.';break;}
  const {error}=await c.from('agent_commission_rates').update({kind:t,value:v,updated_at:new Date().toISOString()}).eq('service',k);if(error){bad=error.message;break;}}
 m.className='msg'+(bad?' err':'');m.textContent=bad||'Saved. New bookings will use these rates.';if(!bad)rates();};
async function list(){const c=await client();const {data}=await c.from('agents').select('*').order('created_at',{ascending:false});
 const rows=[];for(const a of (data||[])){const {data:w}=await c.rpc('agent_wallets',{p_agent:a.user_id});a._w=w;rows.push(a);}
 $('#agRows').innerHTML=rows.length?rows.map(a=>'<tr class="r" data-id="'+a.user_id+'"><td><b>'+E(a.company)+'</b><br><small>'+E(a.city||'')+'</small></td><td>'+E(a.contact_name)+'<br><small>'+E(a.phone)+' · '+E(a.email)+'</small></td><td><span class="st '+(a.status==='approved'?'confirmed':a.status==='pending'?'new':'cancelled')+'">'+a.status+'</span></td><td>'+(Number(a.commission_pct)?Number(a.commission_pct)+'%':'Standard')+'</td><td>'+(a._w?inr(a._w.cash)+'<br><small>commission '+inr(a._w.commission)+' · earned this year '+inr(a._w.commission_fy)+(a._w.commission_fy>20000?' · check TDS':'')+'</small>':'')+'</td><td>›</td></tr>').join(''):'<tr><td colspan="6" class="empty">No agents yet.</td></tr>';
 document.querySelectorAll('#agRows tr[data-id]').forEach(r=>r.onclick=()=>open(rows.find(x=>x.user_id===r.dataset.id)));}
async function open(a){cur=a;$('#agEdit').hidden=false;$('#agEt').textContent=a.company;
 $('#agKv').innerHTML=[['Agent code',a.agent_code],['Contact',a.contact_name],['Mobile',a.phone],['Email',a.email],['City',a.city],['GSTIN',a.gstin],['PAN',a.pan],['GST',a.has_gst?'Yes – '+(a.gstin||''):'No'],['IATA',a.has_iata?'Yes – '+(a.iata||''):'No'],['Other reg.',a.other_reg],['Address',a.address],['Website',a.website],['Logo',a.logo_path?'Uploaded':'Not uploaded'],['Registered',new Date(a.created_at).toLocaleString('en-IN')]].map(([k,v])=>'<dt>'+k+'</dt><dd>'+E(v||'–')+'</dd>').join('');
 $('#agSt').value=a.status;$('#agCom').value=a.commission_pct;$('#agNotes').value=a.admin_notes||'';$('#agMsg').textContent='';
 const c=await client();const ds=a.application_id?await kyc(a.application_id,a):{h:'',m:''};if(cur!==a)return;$('#agDocs').innerHTML=ds.h||'<p class="msg">No documents.</p>';
 const {data:docs}=await c.from('agent_documents').select('*').eq('agent_id',a.user_id).order('created_at');const D={};(docs||[]).forEach(d=>(D[d.booking_id]=D[d.booking_id]||[]).push(d));
 const {data:bk}=await c.from('agent_bookings').select('*').eq('agent_id',a.user_id).order('created_at',{ascending:false});
 $('#agBk').innerHTML=(bk||[]).length?bk.map(b=>'<div class="card" style="margin:8px 0"><b>AB-'+b.id.slice(0,6).toUpperCase()+'</b> · '+E(b.service)+' · '+E(b.travel_date||'')+' · '+E(b.pax||'')+' pax · <span class="st '+(b.status==='confirmed'?'confirmed':'new')+'">'+b.status+'</span><p style="white-space:pre-wrap;margin:6px 0">'+E(b.details)+'</p>'+(b.status==='confirmed'?'<small>Net '+inr(b.net_amount)+' (wallet '+inr(b.paid_cash)+' + commission '+inr(b.paid_commission)+') · commission earned '+inr(b.commission_amount)+'</small><details style="margin-top:8px"><summary><b>Cancel this booking</b></summary><div class="rwf"><label>Refund ₹<input type="number" step="0.01" min="0" max="'+b.net_amount+'" data-rf="'+b.id+'"></label><label>Commission to take back ₹<input type="number" step="0.01" min="0" max="'+b.commission_amount+'" value="'+b.commission_amount+'" data-tb="'+b.id+'"></label><button class="btn o s" data-x="'+b.id+'">Cancel booking and refund</button></div></details>'+'<details style="margin-top:8px"><summary><b>Documents with agent branding</b> ('+(D[b.id]||[]).length+')</summary>'+(D[b.id]||[]).map(d=>'<div class="rwf" style="align-items:center"><span>'+E(d.title)+(d.ref_no?' · '+E(d.ref_no):'')+'</span><button class="btn o s" data-pv="'+d.id+'">Preview</button></div>').join('')+'<div class="rwf" style="margin-top:6px"><select data-dt="'+b.id+'"><option value="ticket">E-ticket</option><option value="hotel">Hotel voucher</option><option value="holiday">Holiday voucher</option><option value="visa">Visa</option><option value="cruise">Cruise voucher</option><option value="transfer">Transfer voucher</option><option value="insurance">Insurance</option><option value="other">Other</option></select><input data-dti="'+b.id+'" placeholder="Title e.g. Mumbai → Delhi, 20 Jan"><input data-dr="'+b.id+'" placeholder="PNR / confirmation no."></div><label>Travellers (one per line)<textarea data-dp="'+b.id+'" style="min-height:50px"></textarea></label><label>Details (one per line, Label: value – e.g. Flight: 6E 2131 · Departs: 20 Jan 06:10 BOM T1 · Hotel: … · Check-in: …)<textarea data-dd="'+b.id+'"></textarea></label><button class="btn s" data-di="'+b.id+'" style="margin-top:6px">Issue document to agent</button></details>':'<div class="rwf" style="align-items:end"><label>Net amount ₹<input type="number" step="0.01" data-n="'+b.id+'" data-sv="'+b.service+'"></label><label>Commission ₹<input type="number" step="0.01" min="0" title="Filled from your commission rates. You can change it." data-cm="'+b.id+'"></label><label>Agent wants to pay from<select data-pw="'+b.id+'">'+[['both','Wallet + commission'],['cash','Wallet only'],['commission','Commission only']].map(o=>'<option value="'+o[0]+'"'+(b.pay_with===o[0]?' selected':'')+'>'+o[1]+'</option>').join('')+'</select></label><button class="btn s" data-c="'+b.id+'">Confirm: take payment, add commission</button><select data-s="'+b.id+'"><option value="">Set status…</option><option>quoted</option><option>cancelled</option><option>completed</option></select></div>')+'</div>').join(''):'<p class="msg">No booking requests.</p>';
 document.querySelectorAll('[data-c]').forEach(x=>x.onclick=async()=>{const id=x.dataset.c;const {error}=await c.rpc('admin_agent_confirm',{p_booking:id,p_net:parseFloat(document.querySelector('[data-n="'+id+'"]').value),p_from:document.querySelector('[data-pw="'+id+'"]').value,p_notes:null,p_commission:parseFloat(document.querySelector('[data-cm="'+id+'"]').value)||0});$('#agMsg').textContent=error?error.message:'Booking confirmed. Payment taken and commission added.';$('#agMsg').className='msg'+(error?' err':'');await list();open(cur);});
 document.querySelectorAll('[data-n]').forEach(x=>x.oninput=()=>{const n=parseFloat(x.value)||0,p=Number(a.commission_pct),k=RT[x.dataset.sv]||{};document.querySelector('[data-cm="'+x.dataset.n+'"]').value=n?(p?Math.round(n*p)/100:k.kind==='flat'?Number(k.value):Math.round(n*Number(k.value||0))/100):'';});
 document.querySelectorAll('[data-x]').forEach(x=>x.onclick=async()=>{const id=x.dataset.x,rf=document.querySelector('[data-rf="'+id+'"]'),m=$('#agMsg');if(rf.value===''){m.className='msg err';m.textContent='Enter the refund amount. Enter 0 if nothing is refunded.';return;}
  if(x.dataset.ok!=='1'){x.dataset.ok='1';x.textContent='Press again to cancel and refund '+inr(rf.value);return;}
  x.disabled=true;const {error}=await c.rpc('admin_agent_cancel',{p_booking:id,p_refund:parseFloat(rf.value)||0,p_take_back:parseFloat(document.querySelector('[data-tb="'+id+'"]').value)||0});await list();await open(cur);m.className='msg'+(error?' err':'');m.textContent=error?error.message:'Booking cancelled. Refund added and commission taken back.';});
 document.querySelectorAll('[data-pv]').forEach(x=>x.onclick=()=>{const d=(docs||[]).find(y=>y.id===x.dataset.pv);if(d)rttAgentDoc(a,d);});
 document.querySelectorAll('[data-di]').forEach(x=>x.onclick=async()=>{const id=x.dataset.di,g=k=>document.querySelector('['+k+'="'+id+'"]').value.trim();if(g('data-dti').length<2||!g('data-dd')){$('#agMsg').textContent='Add a title and the details.';return;}
  const {data:{user}}=await c.auth.getUser();const {error}=await c.from('agent_documents').insert({booking_id:id,agent_id:a.user_id,doc_type:g('data-dt'),title:g('data-dti'),ref_no:g('data-dr')||null,passengers:g('data-dp')||null,details:g('data-dd'),created_by:user&&user.email});
  $('#agMsg').textContent=error?error.message:'Document issued – the agent can download it with their branding.';$('#agMsg').className='msg'+(error?' err':'');open(cur);});
 document.querySelectorAll('[data-s]').forEach(x=>x.onchange=async()=>{if(!x.value)return;const {error}=await c.from('agent_bookings').update({status:x.value,updated_at:new Date().toISOString()}).eq('id',x.dataset.s);$('#agMsg').textContent=error?error.message:'Status updated.';open(cur);});}
$('#agSave').onclick=async()=>{const c=await client();const {error}=await c.rpc('admin_agent_update',{p_agent:cur.user_id,p_status:$('#agSt').value,p_commission:parseFloat($('#agCom').value)||0,p_credit_limit:0,p_notes:$('#agNotes').value});$('#agMsg').textContent=error?error.message:'Saved.';$('#agMsg').className='msg'+(error?' err':'');list();};
$('#agWadd').onclick=async()=>{const c=await client();const k=$('#agWk').value;let a=parseFloat($('#agWa').value);if(!a){$('#agMsg').textContent='Enter an amount.';return;}if(k!=='adjust'&&k!=='com')a=Math.abs(a);
 const {error}=await c.rpc('admin_agent_wallet',{p_agent:cur.user_id,p_wallet:k==='com'?'commission':'cash',p_amount:a,p_kind:k==='com'?'adjust':k,p_ref:$('#agWr').value.trim()||null,p_note:$('#agWn').value.trim()||null});
 $('#agMsg').textContent=error?error.message:'Entry added.';$('#agMsg').className='msg'+(error?' err':'');if(!error){$('#agWa').value='';$('#agWr').value='';$('#agWn').value='';}list();};
async function topups(){const c=await client(),{data,error}=await c.from('agent_topup_requests').select('*').order('created_at',{ascending:false}).limit(60);if(error){$('#tpRows').innerHTML='<p class="msg err">Could not load.</p>';return;}
 const {data:ag}=await c.from('agents').select('user_id,company,agent_code'),N={};(ag||[]).forEach(a=>N[a.user_id]=a);const p=(data||[]).filter(t=>t.status==='pending').reverse(),d=(data||[]).filter(t=>t.status!=='pending').slice(0,10),nm=t=>{const a=N[t.agent_id]||{};return '<b>'+E(a.company||'Agent')+'</b> · '+E(a.agent_code||'');},when=t=>new Date(t.created_at).toLocaleString('en-IN',{dateStyle:'medium',timeStyle:'short'});
 $('#tpRows').innerHTML=(p.length?p.map(t=>'<div class="card" style="margin:8px 0">'+nm(t)+'<br><b style="font-size:20px">'+inr(t.amount)+'</b> · '+(t.method==='upi'?'UPI':'Bank transfer')+' · '+when(t)+'<br>Reference <b>'+E(t.utr)+'</b><div class="rwf" style="margin-top:8px"><label>Amount received in bank ₹<input type="number" step="0.01" data-ta="'+t.id+'" value="'+Number(t.amount)+'"></label><label>Note (reason if rejected)<input data-tn="'+t.id+'" maxlength="200"></label></div><div class="rwf" style="margin-top:8px"><button class="btn" data-ty="'+t.id+'">Approve</button><button class="btn o" data-tx="'+t.id+'">Reject</button></div></div>').join(''):'<p class="msg">No payments waiting.</p>')+(d.length?'<details><summary>Last checked payments</summary>'+d.map(t=>'<p style="margin:6px 0">'+nm(t)+' · '+inr(t.credited||t.amount)+' · '+E(t.utr)+' · '+t.status+(t.note?' · '+E(t.note):'')+'</p>').join('')+'</details>':'');
 const go=async(x,id,yes)=>{const v=k=>document.querySelector('['+k+'="'+id+'"]').value,m=$('#tpMsg');if(yes&&x.dataset.ok!=='1'){x.dataset.ok='1';x.textContent='Money seen in bank: add '+inr(v('data-ta'));return;}x.disabled=true;const {error}=await c.rpc('admin_topup_decide',{p_id:id,p_approve:yes,p_amount:yes?parseFloat(v('data-ta'))||0:null,p_note:v('data-tn')});m.className='msg'+(error?' err':'');m.textContent=error?error.message:yes?'Added to the agent wallet.':'Rejected. The agent can see your reason.';if(error){x.disabled=false;return;}topups();list();};
 document.querySelectorAll('[data-ty]').forEach(x=>x.onclick=()=>go(x,x.dataset.ty,true));document.querySelectorAll('[data-tx]').forEach(x=>x.onclick=()=>go(x,x.dataset.tx,false));
 document.querySelectorAll('[data-ta]').forEach(x=>x.oninput=()=>{const b=document.querySelector('[data-ty="'+x.dataset.ta+'"]');b.dataset.ok='';b.textContent='Approve';});}
const PD=['payee','upi_id','bank','branch','ifsc','account_type','account_no'];
async function payd(){const c=await client(),{data}=await c.from('agent_pay_details').select('*').maybeSingle();if(data)PD.forEach(k=>$('#pd_'+k).value=data[k]||'');}
$('#pdS').onclick=async()=>{const c=await client(),m=$('#pdM'),r={updated_at:new Date().toISOString()};PD.forEach(k=>r[k]=$('#pd_'+k).value.trim()||null);r.account_no=r.account_no&&r.account_no.replace(/\s/g,'');r.ifsc=r.ifsc&&r.ifsc.toUpperCase();const say=(t,e)=>{m.className='msg'+(e?' err':'');m.textContent=t;};if(!r.payee)return say('Enter the name.',1);if(r.account_no&&!/^\d{6,20}$/.test(r.account_no))return say('The account number should have only digits.',1);if(r.ifsc&&!/^[A-Z]{4}0[A-Z0-9]{6}$/.test(r.ifsc))return say('Check the IFSC code.',1);
 const {data:old}=await c.from('agent_pay_details').select('upi_id').maybeSingle();if(old&&old.upi_id!==r.upi_id)r.qr=null;const {error}=await c.from('agent_pay_details').update(r).eq('id',1);say(error?error.message:'Saved. Agents see these details now.'+(r.qr===null?' The QR code is hidden because the UPI ID changed.':''),error);};
btn.onclick=()=>{$('#agDrawer').hidden=false;topups();payd();$('#agEdit').hidden=true;$('#apEdit').hidden=true;apps();rates();list();};
$('#agClose').onclick=()=>$('#agDrawer').hidden=true;
})();
</script>"""

