"""B2B travel agent portal (/agent/) and the admin drawer for agents.
Data: Supabase tables agents, agent_wallet_ledger, agent_bookings (RLS) + RPCs agent_wallets,
admin_agent_update, admin_agent_wallet, admin_agent_confirm."""

AGENT_CSS = """
.ag-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px;border-top:4px solid var(--red)}
.ag-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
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
.ag-get{list-style:none;padding:0;margin:14px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px}.ag-get b{display:block;font-size:18px}
.ag-tabs{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}.ag-tabs button{border:1px solid var(--line);background:#fff;border-radius:999px;padding:8px 16px;font:600 14px 'Jost',sans-serif;cursor:pointer;color:#555}.ag-tabs button.on{background:var(--wine);border-color:var(--wine);color:#fff}
"""


BRAND_FIELDS = """<div class="ag-row"><label>Agency / company name*<input name="company" required maxlength="120"></label><label>Contact person*<input name="contact_name" required maxlength="120"></label></div>
<div class="ag-row"><label>Mobile*<input name="phone" required maxlength="20" inputmode="tel"></label><label>Email*<input name="email" type="email" required maxlength="160"></label></div>
<label>Office address<input name="address" maxlength="300"></label>
<div class="ag-row"><label>City<input name="city" maxlength="80"></label><label>Website<input name="website" maxlength="120" placeholder="www.youragency.com"></label></div>
<div class="ag-row"><label>GST registered?<select name="has_gst"><option value="false">No</option><option value="true">Yes</option></select></label><label class="ag-gst">GSTIN<input name="gstin" maxlength="20"></label></div>
<div class="ag-row"><label>IATA accredited?<select name="has_iata"><option value="false">No</option><option value="true">Yes</option></select></label><label class="ag-iata">IATA number<input name="iata" maxlength="20"></label></div>
<div class="ag-row"><label>PAN<input name="pan" maxlength="12"></label><label>Other registration (TAAI, TAFI, Tourism dept…)<input name="other_reg" maxlength="120"></label></div>
<label>Tagline on your documents (optional)<input name="brand_tagline" maxlength="120"></label>
<label>Your logo (PNG / JPG, up to 1 MB)<input name="logo" type="file" accept="image/png,image/jpeg,image/webp"></label>"""


def agent_page(root, WA, PHONE, cta_band):
    return f"""<section class="ag-top"><div class="wrap" style="max-width:1000px" id="ag">
<div id="ag_load" class="meta" hidden>Loading…</div>

<div id="ag_out"><div class="ag-gate"><h1>Travel agents</h1>
<div class="ag-pick" role="tablist"><button type="button" role="tab" id="agt_r" aria-controls="ag_signup" aria-selected="false" data-pick="signup">Register now</button><button type="button" role="tab" id="agt_l" aria-controls="ag_login" aria-selected="true" class="on" data-pick="login">Log in</button></div>
<form class="ag-form" id="ag_login" role="tabpanel" aria-labelledby="agt_l" onsubmit="return false" novalidate>
<label>Email<input name="email" type="email" required autocomplete="username"></label>
<label>Password<input name="password" type="password" required autocomplete="current-password"></label>
<button class="btn gold" type="submit">Log in</button><button class="btn outline" type="button" data-google>Continue with Google</button><p class="ag-msg" role="status"></p></form>
<form class="ag-form" id="ag_signup" role="tabpanel" aria-labelledby="agt_r" onsubmit="return false" hidden novalidate>
<label>Email<input name="email" type="email" required autocomplete="email"></label>
<label>Choose a password (8 characters or more)<input name="password" type="password" required minlength="8" autocomplete="new-password"></label>
<button class="btn gold" type="submit">Register now</button><button class="btn outline" type="button" data-google>Continue with Google</button><p class="ag-msg" role="status"></p></form>
</div></div>

<form id="ag_reg" class="ag-card ag-form" hidden novalidate><h2 style="margin:0">Register your agency</h2><p class="meta" style="margin:0">Our team checks your details and activates your agent account. Your logo and details are printed on the tickets and vouchers you download.</p>
{BRAND_FIELDS}
<button class="btn gold" type="submit">Submit for approval</button><p class="ag-msg"></p></form>

<div id="ag_wait" class="ag-card" hidden><h2 style="margin-top:0" id="ag_wt">Thank you – your registration is under review</h2><p id="ag_wp">Our team will verify your agency details and activate your account. For anything urgent, call or WhatsApp {PHONE}.</p><button class="btn outline" type="button" data-out>Log out</button></div>

<div id="ag_in" hidden>
<div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:16px"><div><h2 style="margin:0" id="ag_co">Agent dashboard</h2><p class="meta" style="margin:2px 0 0" id="ag_em"></p></div><button class="btn outline" type="button" data-out>Log out</button></div>
<div class="ag-grid" style="margin-bottom:18px">
<div class="ag-card ag-stat"><b id="w_cash">–</b><span>Agent wallet balance</span></div>
<div class="ag-card ag-stat"><b id="w_cred">–</b><span>Credit available (<span id="w_lim">–</span> limit)</span></div>
<div class="ag-card ag-stat"><b id="w_com">–</b><span>Your commission on holiday packages</span></div></div>
<div class="ag-tabs"><button type="button" class="on" data-t="book">New booking</button><button type="button" data-t="hist">My bookings</button><button type="button" data-t="txn">Wallet transactions</button><button type="button" data-t="rech">Recharge wallet</button><button type="button" data-t="brand">My branding</button></div>
<form id="ag_book" class="ag-card ag-form ag-pane" data-p="book" novalidate><h3 style="margin:0">Request a booking at agent net rates</h3>
<div class="ag-row"><label>Service*<select name="service"><option value="flight">Flight</option><option value="hotel">Hotel</option><option value="holiday">Holiday package</option><option value="visa">Visa</option><option value="cruise">Cruise</option><option value="transfer">Transfer / car</option><option value="other">Other</option></select></label>
<label>Travel date<input name="travel_date" type="date"></label></div>
<div class="ag-row"><label>Number of travellers<input name="pax" type="number" min="1" max="500" value="2"></label><label>Client / lead passenger name<input name="client_name" maxlength="120"></label></div>
<label>Details*<textarea name="details" rows="4" maxlength="2000" required placeholder="Route & dates, flight / hotel preference, package name, room type, special requests…"></textarea></label>
<button class="btn gold" type="submit">Send booking request</button><p class="ag-msg"></p>
<p class="meta" style="margin:0">We reply with the net rate. Once you approve, we confirm the booking and debit your agent wallet (or credit wallet, if allowed).</p></form>
<div class="ag-card ag-pane" data-p="hist" hidden><div style="overflow:auto"><table class="ag-tbl"><thead><tr><th>Ref</th><th>Service</th><th>Details</th><th>Travel</th><th>Net amount</th><th>Status</th><th>Documents</th></tr></thead><tbody id="ag_bk"></tbody></table></div></div>
<div class="ag-card ag-pane" data-p="txn" hidden><div style="overflow:auto"><table class="ag-tbl"><thead><tr><th>Date</th><th>Wallet</th><th>Type</th><th>Ref</th><th>Amount</th></tr></thead><tbody id="ag_tx"></tbody></table></div></div>
<div class="ag-card ag-pane" data-p="brand" hidden><h3 style="margin-top:0">Your branding on tickets &amp; vouchers</h3><p class="meta">Everything you download from <b>My bookings</b> – e-tickets, hotel and holiday vouchers – carries only your agency's logo and details below.</p>
<div class="ag-prev" id="ag_prev"></div>
<form id="ag_brand" class="ag-form" novalidate>{BRAND_FIELDS}<button class="btn gold" type="submit">Save branding</button><p class="ag-msg"></p></form></div>
<div class="ag-card ag-pane" data-p="rech" hidden><h3 style="margin-top:0">Recharge your agent wallet</h3><form class="ag-form" id="ag_rc" novalidate><label>Amount (₹)<input name="amt" type="number" min="1000" step="100" required></label><button class="btn gold" type="submit">Request a payment link</button></form>
<p class="meta">We send you a secure Razorpay payment link (UPI, cards, net banking). The amount is added to your wallet as soon as the payment is received.</p></div>
</div>
</div></section>
<section class="alt" id="ag_more"><div class="wrap" style="max-width:1000px"><h2>What you get as a partner agent</h2>
<ul class="ag-get"><li><b>Agent net rates</b>Holidays, Jain yatras, group tours, flights, hotels, visas and cruises.</li><li><b>Your own dashboard</b>Bookings, wallet and commission in one place.</li><li><b>Your name on documents</b>Tickets and vouchers carry your logo and details.</li></ul>
<p class="meta">New agents: register, fill in your agency details, and our team checks them and activates your account. Need help? Call or WhatsApp {PHONE}.</p></div></section>
<script src="/js/agentdoc.js?v=1"></script>
<script>
(function(){{
const pick=k=>{{document.querySelectorAll('[data-pick]').forEach(b=>{{const on=b.dataset.pick===k;b.classList.toggle('on',on);b.setAttribute('aria-selected',on);}});document.getElementById('ag_login').hidden=k!=='login';document.getElementById('ag_signup').hidden=k!=='signup';}};
document.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>{{pick(b.dataset.pick);document.querySelector('#ag_'+b.dataset.pick+' input').focus({{preventScroll:true}});}});
if(location.hash==='#register')pick('signup');
const $=s=>document.querySelector(s),E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const inr=n=>(n<0?'−':'')+'₹'+Math.abs(Number(n||0)).toLocaleString('en-IN',{{maximumFractionDigits:2}});
const show=id=>{{['#ag_load','#ag_out','#ag_reg','#ag_wait','#ag_in'].forEach(x=>$(x).hidden=x!==id);$('#ag_more').hidden=id!=='#ag_out';}};
try{{if(Object.keys(localStorage).some(k=>/^sb-.*auth-token/.test(k)))show('#ag_load');}}catch(_){{}}
const msg=(f,t,k)=>{{const m=f.querySelector('.ag-msg');m.textContent=t;m.className='ag-msg'+(k?' '+k:'');}};
const mail=(s,t)=>{{try{{fetch('https://formsubmit.co/ajax/enquiry@therealtoursandtravels.com',{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify({{_subject:s,message:t,_template:'table',_captcha:'false',source:location.href}})}}).catch(()=>{{}});}}catch(_){{}}}};
const tog=f=>{{f.querySelector('.ag-gst').hidden=f.has_gst.value!=='true';f.querySelector('.ag-iata').hidden=f.has_iata.value!=='true';}};
document.querySelectorAll('#ag_reg,#ag_brand').forEach(f=>{{['has_gst','has_iata'].forEach(n=>f[n].addEventListener('change',()=>tog(f)));tog(f);}});
const KEYS=['company','contact_name','phone','email','address','city','website','gstin','iata','pan','other_reg','brand_tagline'];
const fill=(f,a)=>{{KEYS.forEach(k=>{{if(f[k])f[k].value=a[k]||'';}});f.has_gst.value=a.has_gst?'true':'false';f.has_iata.value=a.has_iata?'true':'false';tog(f);}};
const collect=f=>{{const o={{}};KEYS.forEach(k=>o[k]=f[k].value.trim());o.has_gst=f.has_gst.value==='true';o.has_iata=f.has_iata.value==='true';return o;}};
const check=o=>o.company.length<2||o.contact_name.length<2?'Please enter the agency and contact person name.':o.phone.replace(/\\D/g,'').length<10?'Please enter a valid mobile number.':!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(o.email)?'Please enter a valid email.':o.has_gst&&!/^[0-9A-Z]{{15}}$/i.test(o.gstin)?'Please enter your 15-character GSTIN.':o.has_iata&&o.iata.length<5?'Please enter your IATA number.':'';
window.rttClient().then(async c=>{{
 let U=null,A=null;
 async function logo(f){{const x=f.logo.files[0];if(!x)return undefined;if(x.size>1048576)throw new Error('Logo must be under 1 MB.');const ext=(x.type.split('/')[1]||'png').replace('jpeg','jpg');const path=U.id+'/logo-'+Date.now()+'.'+ext;
  const {{error}}=await c.storage.from('agent-logos').upload(path,x,{{contentType:x.type,upsert:false}});if(error)throw new Error('Logo upload failed – please try a smaller PNG or JPG.');return path;}}
 async function render(){{
  const {{data:{{session}}}}=await c.auth.getSession();U=session&&session.user;
  if(!U)return show('#ag_out');
  const {{data}}=await c.from('agents').select('*').eq('user_id',U.id).maybeSingle();A=data;
  if(!A){{const f=$('#ag_reg');f.email.value=U.email||'';return show('#ag_reg');}}
  if(A.status!=='approved'){{$('#ag_wt').textContent=A.status==='pending'?'Thank you – your registration is under review':'Your agent account is '+A.status;if(A.status!=='pending')$('#ag_wp').textContent='Please call or WhatsApp {PHONE} for help.';return show('#ag_wait');}}
  $('#ag_co').textContent=A.company;$('#ag_em').textContent=A.contact_name+' · '+A.email;show('#ag_in');load();
 }}
 async function load(){{
  const {{data:w}}=await c.rpc('agent_wallets');if(w){{$('#w_cash').textContent=inr(w.cash);$('#w_cred').textContent=inr(Math.max(0,w.credit_limit-w.credit_used));$('#w_lim').textContent=inr(w.credit_limit);}}
  $('#w_com').textContent=Number(A.commission_pct)+'%';fill($('#ag_brand'),A);$('#ag_prev').innerHTML=rttAgentHeader(A);
  const {{data:docs}}=await c.from('agent_documents').select('*').order('created_at');const D={{}};(docs||[]).forEach(d=>(D[d.booking_id]=D[d.booking_id]||[]).push(d));window.__agD=docs||[];
  const {{data:bk}}=await c.from('agent_bookings').select('*').order('created_at',{{ascending:false}}).limit(100);
  $('#ag_bk').innerHTML=(bk||[]).length?bk.map(b=>'<tr><td>AB-'+b.id.slice(0,6).toUpperCase()+'</td><td>'+E(b.service)+'</td><td>'+E(b.details).slice(0,160)+(b.client_name?'<br><small>'+E(b.client_name)+'</small>':'')+'</td><td>'+E(b.travel_date||'')+'</td><td>'+(b.net_amount?inr(b.net_amount):'–')+'</td><td>'+E(b.status==='new'?'Received':b.status)+'</td><td>'+((D[b.id]||[]).map(d=>'<button type="button" class="btn outline" style="padding:6px 12px;font-size:13px;margin:2px 0" data-doc="'+d.id+'">⬇ '+E(d.title).slice(0,40)+'</button>').join('<br>')||'–')+'</td></tr>').join(''):'<tr><td colspan="7" class="meta">No bookings yet.</td></tr>';
  document.querySelectorAll('[data-doc]').forEach(x=>x.onclick=()=>{{const d=window.__agD.find(y=>y.id===x.dataset.doc);if(d)rttAgentDoc(A,d);}});
  const {{data:tx}}=await c.from('agent_wallet_ledger').select('*').order('created_at',{{ascending:false}}).limit(200);
  $('#ag_tx').innerHTML=(tx||[]).length?tx.map(t=>'<tr><td>'+new Date(t.created_at).toLocaleDateString('en-IN',{{dateStyle:'medium'}})+'</td><td>'+(t.wallet==='cash'?'Agent wallet':'Credit wallet')+'</td><td>'+E(t.kind)+(t.note?'<br><small>'+E(t.note)+'</small>':'')+'</td><td>'+E(t.ref||'')+'</td><td class="'+(t.amount<0?'neg':'pos')+'">'+inr(t.amount)+'</td></tr>').join(''):'<tr><td colspan="5" class="meta">No transactions yet.</td></tr>';
 }}
 document.querySelectorAll('.ag-tabs button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.ag-tabs button').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('.ag-pane').forEach(p=>p.hidden=p.dataset.p!==b.dataset.t);}});
 document.querySelectorAll('[data-out]').forEach(b=>b.onclick=async()=>{{await c.auth.signOut();render();}});
 document.querySelectorAll('[data-google]').forEach(b=>b.onclick=async()=>{{await c.auth.signInWithOAuth({{provider:'google',options:{{redirectTo:location.origin+'/agent/'}}}});}});
 $('#ag_login').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;msg(f,'Logging in…');const {{error}}=await c.auth.signInWithPassword({{email:f.email.value.trim(),password:f.password.value}});if(error)return msg(f,'Wrong email or password.','err');render();}});
 $('#ag_signup').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;if(f.password.value.length<8)return msg(f,'Password must be at least 8 characters.','err');msg(f,'Creating…');
  const {{data,error}}=await c.auth.signUp({{email:f.email.value.trim(),password:f.password.value,options:{{emailRedirectTo:location.origin+'/agent/'}}}});
  if(error)return msg(f,error.message,'err');if(!data.session)return msg(f,'Please open the link we emailed you to confirm, then log in here.','ok');render();}});
 $('#ag_reg').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;const o=collect(f);const err=check(o);if(err)return msg(f,err,'err');
  msg(f,'Submitting…');const row={{company:o.company,contact_name:o.contact_name,phone:o.phone,email:o.email,city:o.city||null}};
  const {{error}}=await c.from('agents').insert(row);if(error)return msg(f,'Could not submit. Please try again or WhatsApp {PHONE}.','err');
  try{{const lp=await logo(f);if(lp)o.logo_path=lp;}}catch(x){{msg(f,x.message,'err');}}
  await c.rpc('agent_update_branding',{{p:o}});
  mail('New travel agent registration – '+o.company,Object.entries(o).map(([k,x])=>k+': '+(x===true?'Yes':x===false?'No':(x||''))).join('\\n')+'\\n\\nApprove in Office Admin → Agents.');render();}});
 $('#ag_brand').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;const o=collect(f);const err=check(o);if(err)return msg(f,err,'err');msg(f,'Saving…');
  try{{const lp=await logo(f);if(lp)o.logo_path=lp;}}catch(x){{return msg(f,x.message,'err');}}
  const {{error}}=await c.rpc('agent_update_branding',{{p:o}});if(error)return msg(f,'Could not save. Please try again.','err');f.logo.value='';
  const {{data}}=await c.from('agents').select('*').eq('user_id',U.id).maybeSingle();if(data)A=data;$('#ag_prev').innerHTML=rttAgentHeader(A);$('#ag_co').textContent=A.company;msg(f,'✅ Branding saved.','ok');}});
 $('#ag_book').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;const d=f.details.value.trim();if(d.length<3)return msg(f,'Please add the booking details.','err');
  const row={{service:f.service.value,details:d,travel_date:f.travel_date.value||null,pax:parseInt(f.pax.value)||null,client_name:f.client_name.value.trim()||null}};
  msg(f,'Sending…');const {{data,error}}=await c.from('agent_bookings').insert(row).select('id').single();if(error)return msg(f,'Could not send. Please try again.','err');
  const ref='AB-'+data.id.slice(0,6).toUpperCase();mail('Agent booking request '+ref+' – '+A.company,'Agent: '+A.company+' ('+A.phone+')\\nService: '+row.service+'\\nTravel: '+(row.travel_date||'')+'\\nPax: '+(row.pax||'')+'\\nClient: '+(row.client_name||'')+'\\n'+d);
  f.reset();msg(f,'✅ Request '+ref+' received – we will reply with the net rate shortly.','ok');load();}});
 $('#ag_rc').addEventListener('submit',e=>{{e.preventDefault();const a=parseInt(e.target.amt.value)||0;if(a<1000)return;window.open('https://wa.me/919843121212?text='+encodeURIComponent('Hi The Real Tours and Travels, please send a payment link to recharge my agent wallet with ₹'+a.toLocaleString('en-IN')+'. Agency: '+A.company+' ('+A.email+').'),'_blank','noopener');}});
 c.auth.onAuthStateChange(()=>render());render();
}}).catch(()=>{{show('#ag_load');$('#ag_load').textContent='Could not load. Please refresh the page.';}});
}})();
</script>"""


# --- admin drawer -------------------------------------------------------
ADMIN_BTN = '<button class="btn o s" id="btnAgents" hidden>🤝 Agents</button>'
ADMIN_HTML = r"""<div class="drawer" id="agDrawer" hidden><div class="panel" style="width:min(820px,100%)">
<div style="display:flex;justify-content:space-between;align-items:center"><h2>🤝 B2B travel agents</h2><button class="btn o s" id="agClose">Close</button></div>
<p class="msg">Approve agents, set commission and credit limit, add wallet recharges and confirm agent bookings (the net amount is debited from their wallet).</p>
<h3>Agents</h3><div style="overflow:auto"><table><thead><tr><th>Agency</th><th>Contact</th><th>Status</th><th>Comm.</th><th>Wallet</th><th></th></tr></thead><tbody id="agRows"></tbody></table></div>
<div id="agEdit" hidden class="card" style="margin-top:14px"><h3 style="margin-top:0" id="agEt"></h3><div class="kv" id="agKv"></div>
<div class="rwf"><select id="agSt"><option value="pending">pending</option><option value="approved">approved</option><option value="rejected">rejected</option><option value="suspended">suspended</option></select>
<input id="agCom" type="number" min="0" max="50" step="0.5" placeholder="Commission %"><input id="agLim" type="number" min="0" step="1000" placeholder="Credit limit ₹"></div>
<label>Notes<textarea id="agNotes" maxlength="500"></textarea></label><button class="btn" id="agSave" style="margin-top:8px">Save agent</button>
<h3>Wallet entry</h3><div class="rwf"><select id="agWw"><option value="cash">Agent wallet</option><option value="credit">Credit wallet</option></select>
<select id="agWk"><option value="recharge">Recharge (+)</option><option value="refund">Refund (+)</option><option value="credit_repay">Credit repaid (+)</option><option value="adjust">Adjustment (+/−)</option></select>
<input id="agWa" type="number" step="0.01" placeholder="Amount ₹"><input id="agWr" placeholder="Ref (Razorpay payment ID)"><input id="agWn" placeholder="Note"></div>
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
async function list(){const c=await client();const {data}=await c.from('agents').select('*').order('created_at',{ascending:false});
 const rows=[];for(const a of (data||[])){const {data:w}=await c.rpc('agent_wallets',{p_agent:a.user_id});a._w=w;rows.push(a);}
 $('#agRows').innerHTML=rows.length?rows.map(a=>'<tr class="r" data-id="'+a.user_id+'"><td><b>'+E(a.company)+'</b><br><small>'+E(a.city||'')+'</small></td><td>'+E(a.contact_name)+'<br><small>'+E(a.phone)+' · '+E(a.email)+'</small></td><td><span class="st '+(a.status==='approved'?'confirmed':a.status==='pending'?'new':'cancelled')+'">'+a.status+'</span></td><td>'+Number(a.commission_pct)+'%</td><td>'+(a._w?inr(a._w.cash)+'<br><small>credit '+inr(a._w.credit_used)+' / '+inr(a._w.credit_limit)+'</small>':'')+'</td><td>›</td></tr>').join(''):'<tr><td colspan="6" class="empty">No agents yet.</td></tr>';
 document.querySelectorAll('#agRows tr[data-id]').forEach(r=>r.onclick=()=>open(rows.find(x=>x.user_id===r.dataset.id)));}
async function open(a){cur=a;$('#agEdit').hidden=false;$('#agEt').textContent=a.company;
 $('#agKv').innerHTML=[['Contact',a.contact_name],['Mobile',a.phone],['Email',a.email],['City',a.city],['GSTIN',a.gstin],['PAN',a.pan],['GST',a.has_gst?'Yes – '+(a.gstin||''):'No'],['IATA',a.has_iata?'Yes – '+(a.iata||''):'No'],['Other reg.',a.other_reg],['Address',a.address],['Website',a.website],['Logo',a.logo_path?'Uploaded':'Not uploaded'],['Registered',new Date(a.created_at).toLocaleString('en-IN')]].map(([k,v])=>'<dt>'+k+'</dt><dd>'+E(v||'–')+'</dd>').join('');
 $('#agSt').value=a.status;$('#agCom').value=a.commission_pct;$('#agLim').value=a.credit_limit;$('#agNotes').value=a.admin_notes||'';$('#agMsg').textContent='';
 const c=await client();const {data:docs}=await c.from('agent_documents').select('*').eq('agent_id',a.user_id).order('created_at');const D={};(docs||[]).forEach(d=>(D[d.booking_id]=D[d.booking_id]||[]).push(d));
 const {data:bk}=await c.from('agent_bookings').select('*').eq('agent_id',a.user_id).order('created_at',{ascending:false});
 $('#agBk').innerHTML=(bk||[]).length?bk.map(b=>'<div class="card" style="margin:8px 0"><b>AB-'+b.id.slice(0,6).toUpperCase()+'</b> · '+E(b.service)+' · '+E(b.travel_date||'')+' · '+E(b.pax||'')+' pax · <span class="st '+(b.status==='confirmed'?'confirmed':'new')+'">'+b.status+'</span><p style="white-space:pre-wrap;margin:6px 0">'+E(b.details)+'</p>'+(b.status==='confirmed'?'<small>Net '+inr(b.net_amount)+' from '+b.paid_from+' wallet</small>'+'<details style="margin-top:8px"><summary><b>Documents with agent branding</b> ('+(D[b.id]||[]).length+')</summary>'+(D[b.id]||[]).map(d=>'<div class="rwf" style="align-items:center"><span>'+E(d.title)+(d.ref_no?' · '+E(d.ref_no):'')+'</span><button class="btn o s" data-pv="'+d.id+'">Preview</button></div>').join('')+'<div class="rwf" style="margin-top:6px"><select data-dt="'+b.id+'"><option value="ticket">E-ticket</option><option value="hotel">Hotel voucher</option><option value="holiday">Holiday voucher</option><option value="visa">Visa</option><option value="cruise">Cruise voucher</option><option value="transfer">Transfer voucher</option><option value="insurance">Insurance</option><option value="other">Other</option></select><input data-dti="'+b.id+'" placeholder="Title e.g. Mumbai → Delhi, 20 Jan"><input data-dr="'+b.id+'" placeholder="PNR / confirmation no."></div><label>Travellers (one per line)<textarea data-dp="'+b.id+'" style="min-height:50px"></textarea></label><label>Details (one per line, Label: value – e.g. Flight: 6E 2131 · Departs: 20 Jan 06:10 BOM T1 · Hotel: … · Check-in: …)<textarea data-dd="'+b.id+'"></textarea></label><button class="btn s" data-di="'+b.id+'" style="margin-top:6px">Issue document to agent</button></details>':'<div class="rwf"><input type="number" step="0.01" placeholder="Net amount ₹" data-n="'+b.id+'"><select data-f="'+b.id+'"><option value="cash">Agent wallet</option><option value="credit">Credit wallet</option></select><button class="btn s" data-c="'+b.id+'">Confirm &amp; debit</button><select data-s="'+b.id+'"><option value="">Set status…</option><option>quoted</option><option>cancelled</option><option>completed</option></select></div>')+'</div>').join(''):'<p class="msg">No booking requests.</p>';
 document.querySelectorAll('[data-c]').forEach(x=>x.onclick=async()=>{const id=x.dataset.c;const {error}=await c.rpc('admin_agent_confirm',{p_booking:id,p_net:parseFloat(document.querySelector('[data-n="'+id+'"]').value),p_from:document.querySelector('[data-f="'+id+'"]').value,p_notes:null});$('#agMsg').textContent=error?error.message:'Booking confirmed and wallet debited.';$('#agMsg').className='msg'+(error?' err':'');await list();open(cur);});
 document.querySelectorAll('[data-pv]').forEach(x=>x.onclick=()=>{const d=(docs||[]).find(y=>y.id===x.dataset.pv);if(d)rttAgentDoc(a,d);});
 document.querySelectorAll('[data-di]').forEach(x=>x.onclick=async()=>{const id=x.dataset.di,g=k=>document.querySelector('['+k+'="'+id+'"]').value.trim();if(g('data-dti').length<2||!g('data-dd')){$('#agMsg').textContent='Add a title and the details.';return;}
  const {data:{user}}=await c.auth.getUser();const {error}=await c.from('agent_documents').insert({booking_id:id,agent_id:a.user_id,doc_type:g('data-dt'),title:g('data-dti'),ref_no:g('data-dr')||null,passengers:g('data-dp')||null,details:g('data-dd'),created_by:user&&user.email});
  $('#agMsg').textContent=error?error.message:'Document issued – the agent can download it with their branding.';$('#agMsg').className='msg'+(error?' err':'');open(cur);});
 document.querySelectorAll('[data-s]').forEach(x=>x.onchange=async()=>{if(!x.value)return;const {error}=await c.from('agent_bookings').update({status:x.value,updated_at:new Date().toISOString()}).eq('id',x.dataset.s);$('#agMsg').textContent=error?error.message:'Status updated.';open(cur);});}
$('#agSave').onclick=async()=>{const c=await client();const {error}=await c.rpc('admin_agent_update',{p_agent:cur.user_id,p_status:$('#agSt').value,p_commission:parseFloat($('#agCom').value)||0,p_credit_limit:parseFloat($('#agLim').value)||0,p_notes:$('#agNotes').value});$('#agMsg').textContent=error?error.message:'Saved.';$('#agMsg').className='msg'+(error?' err':'');list();};
$('#agWadd').onclick=async()=>{const c=await client();const k=$('#agWk').value;let a=parseFloat($('#agWa').value);if(!a){$('#agMsg').textContent='Enter an amount.';return;}if(k!=='adjust')a=Math.abs(a);
 const {error}=await c.rpc('admin_agent_wallet',{p_agent:cur.user_id,p_wallet:$('#agWw').value,p_amount:a,p_kind:k,p_ref:$('#agWr').value.trim()||null,p_note:$('#agWn').value.trim()||null});
 $('#agMsg').textContent=error?error.message:'Entry added.';$('#agMsg').className='msg'+(error?' err':'');if(!error){$('#agWa').value='';$('#agWr').value='';$('#agWn').value='';}list();};
btn.onclick=()=>{$('#agDrawer').hidden=false;$('#agEdit').hidden=true;list();};
$('#agClose').onclick=()=>$('#agDrawer').hidden=true;
})();
</script>"""

