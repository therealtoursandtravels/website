"""Host a Group Trip: customers post a trip (checked by the office before it goes live), others request to join.
Data: Supabase tables group_trips / group_trip_requests (see supabase/migrations/20261208_group_trips.sql).
Public list comes from the list_group_trips() function, which never returns phone numbers or emails."""

GT_CSS = """
.gt-head{text-align:center;max-width:760px;margin:0 auto 22px}.gt-head .kicker{justify-content:center;color:var(--crimson)}.gt-head h2{margin:6px 0 8px}.gt-head .lead{margin:0;color:var(--muted)}
.vform .chk input[type=checkbox]{width:20px;height:20px;accent-color:var(--red);flex:none}
.gt-steps{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:18px;counter-reset:gs}
.gt-step{background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px 16px;position:relative}
.gt-step b{display:block;font-size:17px;color:var(--wine);margin:6px 0 4px}.gt-step p{margin:0;color:var(--muted);font-size:14.5px;line-height:1.5}
.gt-step .n{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;background:var(--red);color:#fff;font-weight:700}
.gt-safe{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}.gt-safe span{background:#fff;border:1px solid var(--line);border-radius:999px;padding:7px 13px;font-size:14px;color:var(--ink)}
.gt-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:6px 0 16px}.gt-bar input,.gt-bar select{font:400 16px 'Jost',sans-serif;padding:11px 14px;border:1px solid var(--line);border-radius:12px;background:#fff}.gt-bar input{flex:1 1 240px}
.gt-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.gt-card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px;display:flex;flex-direction:column;gap:10px;box-shadow:0 10px 26px rgba(0,0,0,.04)}
.gt-card.hl{outline:3px solid var(--gold,#C8A25A)}
.gt-card h3{margin:0;font-size:19px;color:var(--wine);line-height:1.3}.gt-dest{font-weight:600;color:var(--crimson)}
.gt-meta{display:flex;flex-wrap:wrap;gap:6px}.gt-meta span{background:var(--bg);border:1px solid var(--line);border-radius:999px;padding:3px 10px;font-size:13px;color:#4a3b3c}
.gt-host{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--muted)}.gt-av{width:34px;height:34px;border-radius:50%;background:#fdf0f0;color:var(--crimson);display:flex;align-items:center;justify-content:center;font-weight:700}
.gt-spots{height:8px;background:#f1ecec;border-radius:99px;overflow:hidden}.gt-spots i{display:block;height:100%;background:var(--red);border-radius:99px}
.gt-spt{font-size:13.5px;color:var(--muted);display:flex;justify-content:space-between}
.gt-it{font-size:14px;color:#4a3b3c;white-space:pre-wrap;max-height:4.6em;overflow:hidden}.gt-it.open{max-height:none}
.gt-card .btns{margin-top:auto;display:flex;gap:8px;flex-wrap:wrap}.gt-card .btn{padding:9px 16px;font-size:14.5px}
.gt-empty{background:#fff;border:1px dashed #d9c9ca;border-radius:20px;padding:28px;text-align:center;color:var(--muted)}
.gt-prog{display:flex;gap:6px;margin-bottom:4px}.gt-prog i{flex:1;height:6px;border-radius:99px;background:#eee4e4}.gt-prog i.on{background:var(--red)}
.gt-pt{font-size:13px;color:var(--muted);font-weight:600;letter-spacing:.3px;text-transform:uppercase}
.gt-nav{display:flex;gap:10px;flex-wrap:wrap}
.gt-login{background:#fff;border:1px solid var(--line);border-radius:20px;padding:26px;text-align:center;display:grid;gap:12px;justify-items:center}
.gt-done{background:#fff;border:1px solid var(--line);border-radius:20px;padding:30px;text-align:center}.gt-done .ok{font-size:46px}
.gt-mine{display:grid;gap:14px}.gt-mt{background:#fff;border:1px solid var(--line);border-radius:18px;padding:16px}
.gt-mt h4{margin:0 0 4px;font-size:17px;color:var(--wine)}.gt-st{display:inline-block;border-radius:999px;padding:2px 10px;font-size:12.5px;font-weight:700}
.gt-st.pending{background:#fff4e5;color:#b25e00}.gt-st.approved,.gt-st.accepted{background:#e8f5ec;color:#1b7f3b}.gt-st.rejected,.gt-st.declined{background:#fdecee;color:#c8102e}.gt-st.closed,.gt-st.withdrawn{background:#f2f2f2;color:#777}
.gt-rq{border-top:1px dashed var(--line);margin-top:10px;padding-top:10px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;font-size:14.5px}
.gt-rq small{display:block;color:var(--muted)}.gt-rq .btn{padding:6px 12px;font-size:13.5px}
.gt-sheet{position:fixed;inset:0;z-index:300;background:rgba(20,15,15,.45);display:flex;align-items:flex-end;justify-content:center}.gt-sheet[hidden]{display:none}
.gt-pan{width:100%;max-width:520px;max-height:88vh;overflow:auto;background:#fff;border-radius:20px 20px 0 0;padding:18px 18px calc(18px + env(safe-area-inset-bottom))}
@media(min-width:700px){.gt-sheet{align-items:center}.gt-pan{border-radius:20px}}
@media(max-width:900px){.gt-steps{grid-template-columns:1fr 1fr}}
@media(max-width:520px){.gt-steps{grid-template-columns:1fr}.gt-list{grid-template-columns:1fr}}
"""


def group_trips_page(PHONE, PHONE_RAW, EMAIL, WA, cta_band):
    return f"""
<section class="hero home-hero photo-hero" style="--hero:url(../img/h-friends.jpg)"><div class="wrap"><div>
<div class="crumbs"><a href="../">Home</a> › Host a Group Trip</div>
<span class="kicker">✨ New · Host a Group Trip</span>
<h1>Trip pe jaana hai, par group nahi mil raha? Make your own.</h1>
<p>Post your trip – where, when, how many people and your budget. Our team checks it, it goes live, and travellers ask to join your group. We then book flights or trains, hotels and sightseeing for everyone together.</p>
<div class="btns"><a class="btn gold" href="#host">＋ Host a trip – free</a><a class="btn ghost" href="#trips">🔎 Join an open trip</a></div>
</div></div></section>

<section><div class="wrap">
<div class="gt-head"><span class="kicker">How it works</span><h2>Host your own group trip in 4 steps</h2></div>
<div class="gt-steps">
<div class="gt-step"><span class="n">1</span><b>Sign up free</b><p>Create your free account with Google or email – takes a few seconds.</p></div>
<div class="gt-step"><span class="n">2</span><b>Tap “Host a trip”</b><p>On this page or in our app under “Group Trip”.</p></div>
<div class="gt-step"><span class="n">3</span><b>Add your trip details</b><p>Destination, dates, group size, who can join, budget and a rough plan.</p></div>
<div class="gt-step"><span class="n">4</span><b>Go live &amp; meet your group</b><p>We check your trip, it goes live, people ask to join – you choose who comes along.</p></div>
</div>
<div class="gt-safe"><span>🛡️ Every trip checked by our team</span><span>🔒 Phone numbers never shown publicly</span><span>✅ You approve who joins</span><span>🧳 One booking for the whole group</span><span>🏢 Since 1981, Mulund West</span></div>
</div></section>

<section class="alt" id="trips"><div class="wrap">
<div class="gt-head"><span class="kicker">Open trips</span><h2>Join a group that's already going</h2><p class="lead">Pick a trip, tap “Request to join”, and the host gets your request.</p></div>
<div class="gt-bar"><input type="search" id="gtQ" placeholder="Search destination, e.g. Goa, Manali, Dubai…" aria-label="Search trips"><select id="gtType" aria-label="Who can join"><option value="">Anyone can join</option><option>Women only</option><option>Families</option><option>Students</option><option>Senior citizens</option><option>Couples</option></select></div>
<div id="gtList" class="gt-list"><div class="gt-empty">Loading open trips…</div></div>
</div></section>

<section id="host"><div class="wrap" style="max-width:860px">
<div class="gt-head"><span class="kicker">Host a trip</span><h2>Don't wait for a plan. Make one.</h2><p class="lead">Takes about a minute. Our team checks every trip before it goes live – usually the same day.</p></div>
<div id="gtLogin" class="gt-login" hidden><b style="font-size:19px;color:var(--wine)">Step 1: Sign up free</b><p class="meta" style="margin:0">Log in or create a free account to host a trip or ask to join one. It also keeps your details ready for bookings.</p><button type="button" class="btn gold" id="gtGoLogin">👤 Log in / Sign up free</button></div>
<form id="gtForm" class="vform" novalidate hidden>
<div><div class="gt-prog"><i class="on"></i><i></i><i></i></div><span class="gt-pt" id="gtPt">Step 1 of 3 · Where and when</span></div>
<div data-s="1" class="gt-sec" style="display:grid;gap:14px">
<label>Trip name*<input name="title" required minlength="5" maxlength="80" placeholder="e.g. New Year 2027 in Goa – friends trip"></label>
<label>Destination*<input name="destination" required maxlength="120" placeholder="e.g. Manali, Kerala, Dubai, Thailand"></label>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Start date*<input name="start_date" type="date" required></label><label>Number of days*<input name="days" type="number" min="1" max="45" value="5" required></label></div>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Departing from<input name="departing_from" maxlength="60" value="Mumbai"></label><label>Travel by<select name="travel_by"><option>Not decided</option><option>Flight</option><option>Train</option><option>Road</option></select></label></div>
</div>
<div data-s="2" class="gt-sec" style="display:grid;gap:14px" hidden>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Total group size (incl. you)*<input name="group_size" type="number" min="2" max="60" value="8" required></label><label>Who can join<select name="group_type"><option>Anyone</option><option>Women only</option><option>Families</option><option>Students</option><option>Senior citizens</option><option>Couples</option></select></label></div>
<label>Budget per person<select name="budget"><option value="">Not sure yet</option><option>Under ₹15,000</option><option>₹15,000 – ₹30,000</option><option>₹30,000 – ₹60,000</option><option>₹60,000 – ₹1 lakh</option><option>Above ₹1 lakh</option></select></label>
<label>Rough plan <small>(optional – places, activities, the vibe)</small><textarea name="itinerary" rows="4" maxlength="2000" placeholder="e.g. Day 1 Baga beach & New Year party, Day 2 North Goa forts, Day 3 South Goa beaches…"></textarea></label>
</div>
<div data-s="3" class="gt-sec" style="display:grid;gap:14px" hidden>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Your name*<input name="host_name" required maxlength="60" autocomplete="name"></label><label>Your city<input name="host_city" maxlength="60" autocomplete="address-level2"></label></div>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Mobile*<input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel"></label><label>Email<input name="email" type="email" maxlength="160" autocomplete="email"></label></div>
<p class="meta" style="margin:0;font-size:13.5px">🔒 Only your first name and city are shown on the trip. Your mobile and email are seen only by our team, to help you book.</p>
<label class="chk"><input type="checkbox" name="agree"><span>I agree that The Real Tours and Travels checks my trip before it goes live, and I'll only accept people I'm comfortable travelling with. <a href="../terms/">Terms</a></span></label>
</div>
<div class="gt-nav"><button type="button" class="btn outline" id="gtBack" hidden>← Back</button><button type="button" class="btn gold" id="gtNext">Continue →</button><button type="submit" class="btn gold" id="gtSubmit" hidden>🚀 Publish my trip</button></div>
<p class="vmsg" role="status" aria-live="polite"></p>
</form>
<div id="gtDone" class="gt-done" hidden><div class="ok">✅</div><h3 style="margin:6px 0;color:var(--wine)">Trip submitted!</h3><p>Our team will check it and make it live – usually the same day. We may call you to confirm a few details. Once it's live you'll see join requests below under <b>My group trips</b>.</p><div class="btns" style="justify-content:center"><a class="btn outline" href="#mine">See my trips</a><button type="button" class="btn gold" id="gtAnother">＋ Host another trip</button></div></div>
</div></section>

<section class="alt" id="mine" hidden><div class="wrap" style="max-width:860px">
<div class="gt-head"><span class="kicker">My account</span><h2>My group trips</h2></div>
<div id="gtMine" class="gt-mine"></div>
<h3 style="margin:26px 0 10px;color:var(--wine)">Trips I asked to join</h3><div id="gtMyReq" class="gt-mine"></div>
</div></section>

<section><div class="wrap two"><div><h2>Why host with us?</h2><ul class="ticks"><li>Real travel agency since 1981 – not just an app</li><li>We check every trip before it goes live</li><li>Group rates on flights, trains, hotels and buses</li><li>One coordinator and one plan for the whole group</li><li>Jain and vegetarian food, senior-friendly pace on request</li></ul></div>
<div><h2>Travel safe</h2><p>Only first names and cities are public. Chat and plan through our team, meet your group before the trip if you can, and tell your family your plans. Questions? Call or WhatsApp <a href="tel:{PHONE_RAW}">{PHONE}</a>.</p><p><a class="btn red" href="#host">＋ Host a trip</a></p></div></div></section>
{cta_band()}

<div class="gt-sheet" id="gtSheet" hidden><div class="gt-pan">
<div style="display:flex;justify-content:space-between;align-items:center;gap:10px"><b style="font-size:18px;color:var(--wine)" id="gtSheetT">Request to join</b><button type="button" class="trv-x" id="gtSheetX" aria-label="Close">✕</button></div>
<p class="meta" id="gtSheetD" style="margin:4px 0 12px"></p>
<form id="gtJoin" class="vform anoborder" novalidate>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Your name*<input name="name" required maxlength="60" autocomplete="name"></label><label>City<input name="city" maxlength="60"></label></div>
<div class="row" style="grid-template-columns:1fr 1fr"><label>Mobile*<input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel"></label><label>People joining (incl. you)<input name="travellers" type="number" min="1" max="10" value="1"></label></div>
<label>Message to the host <small>(optional)</small><textarea name="message" rows="3" maxlength="500" placeholder="Say hi – a little about you and why this trip"></textarea></label>
<p class="meta" style="margin:0;font-size:13.5px">🔒 The host sees only your first name, city and message. Your mobile is seen only by our team.</p>
<button class="btn gold" type="submit">Send join request</button><p class="vmsg" role="status" aria-live="polite"></p>
</form></div></div>

<script>
(function(){{
const $=s=>document.querySelector(s),E=x=>String(x==null?'':x).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c]);
const msg=(f,t,cls)=>{{const m=f.querySelector('.vmsg');m.className='vmsg'+(cls?' '+cls:'');m.textContent=t;}};
const fd=d=>new Date(d+'T00:00').toLocaleDateString('en-IN',{{day:'numeric',month:'short',year:'numeric'}});
const notify=(s,t,r)=>{{try{{fetch('https://formsubmit.co/ajax/{EMAIL}',{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify({{_subject:s,message:t,_replyto:r||'',_template:'table',_captcha:'false'}})}}).catch(()=>{{}});}}catch(_){{}}}};
const today=new Date(Date.now()-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,10);
const F=$('#gtForm');F.start_date.min=today;
let TRIPS=[],SESSION=null,C=null,joinTrip=null;
const want=new URLSearchParams(location.search).get('trip');
function card(t){{
 const left=Math.max(t.group_size-t.joined,0),pct=Math.min(100,Math.round(t.joined/t.group_size*100));
 const end=new Date(new Date(t.start_date+'T00:00').getTime()+(t.days-1)*864e5);
 return '<article class="gt-card'+(t.id===want?' hl':'')+'" id="trip-'+t.id+'"><div class="gt-dest">📍 '+E(t.destination)+'</div><h3>'+E(t.title)+'</h3>'
 +'<div class="gt-meta"><span>📅 '+fd(t.start_date)+(t.days>1?' – '+end.toLocaleDateString('en-IN',{{day:'numeric',month:'short'}}):'')+'</span><span>🕒 '+t.days+' day'+(t.days>1?'s':'')+'</span><span>👥 '+E(t.group_type)+'</span>'+(t.budget?'<span>💰 '+E(t.budget)+'</span>':'')+(t.travel_by&&t.travel_by!=='Not decided'?'<span>'+(t.travel_by==='Flight'?'✈️':t.travel_by==='Train'?'🚆':'🚌')+' '+E(t.travel_by)+'</span>':'')+(t.departing_from?'<span>From '+E(t.departing_from)+'</span>':'')+'</div>'
 +(t.itinerary?'<div class="gt-it">'+E(t.itinerary)+'</div>':'')
 +'<div class="gt-spt"><span>'+t.joined+' of '+t.group_size+' in the group</span><b>'+(left?left+' spot'+(left>1?'s':'')+' left':'Group full')+'</b></div><div class="gt-spots"><i style="width:'+pct+'%"></i></div>'
 +'<div class="gt-host"><span class="gt-av">'+E((t.host_name||'?')[0].toUpperCase())+'</span><span>Hosted by <b>'+E(t.host_name)+'</b>'+(t.host_city?' · '+E(t.host_city):'')+'</span></div>'
 +'<div class="btns">'+(left?'<button type="button" class="btn gold" data-join="'+t.id+'">🙋 Request to join</button>':'')+'<a class="btn outline" target="_blank" rel="noopener" href="https://wa.me/?text='+encodeURIComponent('Join this group trip: '+t.title+' ('+t.destination+', '+fd(t.start_date)+') – https://www.therealtoursandtravels.com/group-trips/?trip='+t.id)+'">↗ Share</a></div></article>';
}}
function render(){{
 const q=$('#gtQ').value.trim().toLowerCase(),ty=$('#gtType').value;
 const L=TRIPS.filter(t=>(!ty||t.group_type===ty)&&(!q||(t.destination+' '+t.title+' '+(t.itinerary||'')).toLowerCase().includes(q)));
 $('#gtList').innerHTML=L.length?L.map(card).join(''):'<div class="gt-empty" style="grid-column:1/-1">'+(TRIPS.length?'No trips match your search.':'No open trips right now – <b>be the first to host one!</b>')+'<br><a class="btn gold" href="#host" style="margin-top:12px">＋ Host a trip</a></div>';
 if(want){{const el=document.getElementById('trip-'+want);if(el)setTimeout(()=>el.scrollIntoView({{behavior:'smooth',block:'center'}}),200);}}
}}
$('#gtQ').addEventListener('input',render);$('#gtType').addEventListener('change',render);
function goLogin(){{try{{localStorage.setItem('rtt_next',location.pathname+location.search+'#host');}}catch(_){{}}location.href='../account/#signup';}}
$('#gtGoLogin').onclick=goLogin;
// Host form: 3 short steps
let step=1;const PT=['Where and when','Your group','Your details'];
function show(){{F.querySelectorAll('.gt-sec').forEach(s=>s.hidden=+s.dataset.s!==step);F.querySelectorAll('.gt-prog i').forEach((i,k)=>i.classList.toggle('on',k<step));$('#gtPt').textContent='Step '+step+' of 3 · '+PT[step-1];$('#gtBack').hidden=step===1;$('#gtNext').hidden=step===3;$('#gtSubmit').hidden=step!==3;msg(F,'');}}
function check(s){{
 if(s===1){{if(F.title.value.trim().length<5)return 'Please give your trip a name (at least 5 letters).';if(F.destination.value.trim().length<2)return 'Please enter the destination.';if(!F.start_date.value||F.start_date.value<today)return 'Please choose a start date from today onwards.';const d=+F.days.value;if(!(d>=1&&d<=45))return 'Number of days should be between 1 and 45.';}}
 if(s===2){{const g=+F.group_size.value;if(!(g>=2&&g<=60))return 'Group size should be between 2 and 60.';}}
 if(s===3){{if(F.host_name.value.trim().length<2)return 'Please enter your name.';const ph=F.phone.value.replace(/[^0-9]/g,'');if(ph.length<10||ph.length>13)return 'Please enter a valid 10-digit mobile number.';if(F.email.value&&!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(F.email.value.trim()))return 'Please enter a valid email.';if(!F.agree.checked)return 'Please tick the box to agree.';}}
 return '';
}}
$('#gtNext').onclick=()=>{{const e=check(step);if(e)return msg(F,e,'err');step++;show();F.scrollIntoView({{behavior:'smooth',block:'start'}});}};
$('#gtBack').onclick=()=>{{step--;show();}};
$('#gtAnother').onclick=()=>{{F.reset();F.departing_from.value='Mumbai';prefill();step=1;show();F.hidden=false;$('#gtDone').hidden=true;}};
function prefill(){{const p=window.RTT_PROFILE||{{}};if(p.name&&!F.host_name.value)F.host_name.value=p.name;if(p.phone&&!F.phone.value)F.phone.value=p.phone;if(SESSION&&!F.email.value)F.email.value=p.email||SESSION.user.email||'';const J=$('#gtJoin');if(p.name&&!J.name.value)J.name.value=p.name;if(p.phone&&!J.phone.value)J.phone.value=p.phone;}}
F.addEventListener('submit',async e=>{{e.preventDefault();for(const s of [1,2,3]){{const er=check(s);if(er){{step=s;show();return msg(F,er,'err');}}}}
 const b=$('#gtSubmit');b.disabled=true;msg(F,'Publishing…');
 const row={{title:F.title.value.trim(),destination:F.destination.value.trim(),start_date:F.start_date.value,days:+F.days.value,departing_from:F.departing_from.value.trim()||null,travel_by:F.travel_by.value,group_size:+F.group_size.value,group_type:F.group_type.value,budget:F.budget.value||null,itinerary:F.itinerary.value.trim()||null,host_name:F.host_name.value.trim(),host_city:F.host_city.value.trim()||null,phone:F.phone.value.replace(/[^0-9+]/g,''),email:F.email.value.trim()||null}};
 const {{data,error}}=await C.from('group_trips').insert(row).select('id').maybeSingle();b.disabled=false;
 if(error){{msg(F,/3 open/.test(error.message)?error.message:'Could not publish – please check the details and try again, or WhatsApp us.','err');return;}}
 notify('New group trip to check – '+row.title,'A customer wants to host a group trip. Approve or reject it in Office admin → Group trips.\\n\\nTrip: '+row.title+'\\nDestination: '+row.destination+'\\nStart: '+row.start_date+' · '+row.days+' days\\nGroup size: '+row.group_size+' · '+row.group_type+'\\nBudget: '+(row.budget||'-')+'\\nHost: '+row.host_name+' ('+(row.host_city||'')+')\\nMobile: '+row.phone+'\\nEmail: '+(row.email||'')+'\\n\\nPlan: '+(row.itinerary||'-'),row.email);
 F.hidden=true;$('#gtDone').hidden=false;$('#gtDone').scrollIntoView({{behavior:'smooth',block:'center'}});loadMine();}});
// Join request
const S=$('#gtSheet'),J=$('#gtJoin');
document.addEventListener('click',e=>{{const b=e.target.closest('[data-join]');if(!b)return;const t=TRIPS.find(x=>x.id===b.dataset.join);if(!t)return;
 if(!SESSION){{try{{localStorage.setItem('rtt_next',location.pathname+'?trip='+t.id);}}catch(_){{}}location.href='../account/#signup';return;}}
 joinTrip=t;$('#gtSheetT').textContent='Join: '+t.title;$('#gtSheetD').textContent='📍 '+t.destination+' · '+fd(t.start_date)+' · hosted by '+t.host_name;J.travellers.max=Math.max(1,Math.min(10,t.group_size-t.joined));msg(J,'');prefill();S.hidden=false;}});
$('#gtSheetX').onclick=()=>S.hidden=true;S.addEventListener('click',e=>{{if(e.target===S)S.hidden=true;}});
J.addEventListener('submit',async e=>{{e.preventDefault();const ph=J.phone.value.replace(/[^0-9]/g,'');
 if(J.name.value.trim().length<2)return msg(J,'Please enter your name.','err');if(ph.length<10||ph.length>13)return msg(J,'Please enter a valid 10-digit mobile number.','err');
 const row={{trip_id:joinTrip.id,name:J.name.value.trim(),city:J.city.value.trim()||null,phone:J.phone.value.replace(/[^0-9+]/g,''),email:(SESSION&&SESSION.user.email)||null,travellers:Math.max(1,+J.travellers.value||1),message:J.message.value.trim()||null}};
 msg(J,'Sending…');const {{error}}=await C.from('group_trip_requests').insert(row);
 if(error){{msg(J,/duplicate|unique/i.test(error.message)?'You have already asked to join this trip – see “Trips I asked to join” below.':'Could not send – please try again, or WhatsApp us.','err');return;}}
 notify('Join request – '+joinTrip.title,'Someone wants to join a hosted group trip.\\n\\nTrip: '+joinTrip.title+' ('+joinTrip.destination+', '+joinTrip.start_date+')\\nName: '+row.name+'\\nCity: '+(row.city||'')+'\\nMobile: '+row.phone+'\\nEmail: '+(row.email||'')+'\\nPeople: '+row.travellers+'\\nMessage: '+(row.message||'-'),row.email);
 msg(J,'✅ Request sent! The host will see it, and we\\'ll WhatsApp you once you are in.','ok');J.message.value='';loadMine();setTimeout(()=>S.hidden=true,2200);}});
// My trips & requests
const STL={{pending:'Waiting for our check',approved:'Live',rejected:'Not approved',closed:'Closed',accepted:'Accepted 🎉',declined:'Declined',withdrawn:'Withdrawn'}};
async function loadMine(){{if(!SESSION)return;$('#mine').hidden=false;
 const [{{data:T}},{{data:R}},{{data:M}}]=await Promise.all([C.from('group_trips').select('*').order('created_at',{{ascending:false}}),C.rpc('my_group_trip_requests'),C.from('group_trip_requests').select('id,trip_id,travellers,status,created_at').order('created_at',{{ascending:false}})]);
 const RQ=R||[];
 $('#gtMine').innerHTML=(T&&T.length)?T.map(t=>{{const rs=RQ.filter(r=>r.trip_id===t.id);return '<div class="gt-mt"><h4>'+E(t.title)+'</h4><span class="gt-st '+t.status+'">'+STL[t.status]+'</span> <small class="meta">📍 '+E(t.destination)+' · '+fd(t.start_date)+' · '+t.group_size+' people</small>'
  +(t.status==='approved'?'<div style="margin-top:8px"><a class="btn outline" style="padding:6px 12px;font-size:13.5px" target="_blank" rel="noopener" href="https://wa.me/?text='+encodeURIComponent('I am hosting a group trip – '+t.title+' ('+t.destination+', '+fd(t.start_date)+'). Join here: https://www.therealtoursandtravels.com/group-trips/?trip='+t.id)+'">↗ Share on WhatsApp</a></div>':'')
  +(rs.length?rs.map(r=>'<div class="gt-rq"><div><b>'+E(r.name)+'</b>'+(r.city?' · '+E(r.city):'')+' · '+r.travellers+' '+(r.travellers>1?'people':'person')+(r.message?'<small>“'+E(r.message)+'”</small>':'')+'<small><span class="gt-st '+r.status+'">'+STL[r.status]+'</span></small></div>'+(r.status==='pending'?'<div style="display:flex;gap:6px"><button type="button" class="btn gold" data-acc="'+r.id+'">Accept</button><button type="button" class="btn outline" data-dec="'+r.id+'">Decline</button></div>':'')+'</div>').join(''):(t.status==='approved'?'<div class="gt-rq"><small>No join requests yet – share your trip to fill the group faster.</small></div>':''))
  +(['pending','approved'].includes(t.status)?'<div style="margin-top:10px"><button type="button" class="linkbtn" data-close="'+t.id+'">Close this trip</button></div>':'')+'</div>';}}).join(''):'<div class="gt-empty">You haven\\'t hosted a trip yet. <a href="#host">Host one now →</a></div>';
 const MM=M||[];let names={{}};TRIPS.forEach(t=>names[t.id]=t);
 $('#gtMyReq').innerHTML=MM.length?MM.map(r=>{{const t=names[r.trip_id];return '<div class="gt-mt"><h4>'+(t?E(t.title):'Group trip')+'</h4><span class="gt-st '+r.status+'">'+STL[r.status]+'</span> '+(t?'<small class="meta">📍 '+E(t.destination)+' · '+fd(t.start_date)+'</small>':'')+(['pending','accepted'].includes(r.status)?'<div style="margin-top:8px"><button type="button" class="linkbtn" data-wd="'+r.id+'">Withdraw my request</button></div>':'')+'</div>';}}).join(''):'<div class="gt-empty">No requests yet. <a href="#trips">Browse open trips →</a></div>';
}}
document.addEventListener('click',async e=>{{
 const a=e.target.closest('[data-acc],[data-dec]');if(a){{a.disabled=true;const {{error}}=await C.rpc('respond_group_trip_request',{{p_id:a.dataset.acc||a.dataset.dec,p_accept:!!a.dataset.acc}});if(error)alert(error.message);else if(a.dataset.acc)notify('Host accepted a join request','A host accepted a join request. Please create the WhatsApp group and start the booking. See Office admin → Group trips.');loadMine();loadTrips();return;}}
 const c=e.target.closest('[data-close]');if(c&&c.closest('.gt-mt')){{if(!c.dataset.sure){{c.dataset.sure=1;c.textContent='Tap again to close this trip';return;}}await C.rpc('close_group_trip',{{p_id:c.dataset.close}});loadMine();loadTrips();return;}}
 const w=e.target.closest('[data-wd]');if(w){{if(!w.dataset.sure){{w.dataset.sure=1;w.textContent='Tap again to withdraw';return;}}await C.rpc('withdraw_group_trip_request',{{p_id:w.dataset.wd}});loadMine();}}
}});
async function loadTrips(){{const {{data,error}}=await C.rpc('list_group_trips');if(error){{$('#gtList').innerHTML='<div class="gt-empty" style="grid-column:1/-1">Could not load trips right now. Please refresh, or WhatsApp us on <a href="{WA}" target="_blank" rel="noopener">{PHONE}</a>.</div>';return;}}TRIPS=data||[];render();}}
window.rttClient().then(async c=>{{C=c;const {{data:{{session}}}}=await c.auth.getSession();SESSION=session;
 loadTrips();
 if(session){{F.hidden=false;$('#gtLogin').hidden=true;let n=0;const iv=setInterval(()=>{{prefill();if(window.RTT_PROFILE||++n>20)clearInterval(iv);}},250);loadMine();}}else{{$('#gtLogin').hidden=false;}}
 show();
}}).catch(()=>{{$('#gtList').innerHTML='<div class="gt-empty" style="grid-column:1/-1">Could not load trips. Please check your internet connection and refresh.</div>';$('#gtLogin').hidden=false;}});
}})();
</script>"""

GT_CSS += """
.ah-gt{display:flex;align-items:center;gap:14px;margin-top:22px;padding:14px 14px 14px 12px;border-radius:16px;text-decoration:none;color:var(--ink);background:#fff;border:1px solid #ecdcdd;border-left:4px solid #8f1d24;box-shadow:0 4px 14px rgba(143,29,36,.07);-webkit-tap-highlight-color:transparent;transition:transform .15s,box-shadow .15s}
.ah-gt:active{transform:scale(.98)}.ah-gt:hover{box-shadow:0 8px 20px rgba(143,29,36,.12)}
.ah-gt-ic{flex:none;display:grid;place-items:center;width:52px;height:52px;border-radius:50%;border:1.5px dashed #cfa9ac;color:#8f1d24;background:radial-gradient(circle,#fff 58%,#fbf4f4 59%)}.ah-gt-ic svg{width:24px;height:24px}
.ah-gt-t{display:grid;gap:3px;flex:1;min-width:0}.ah-gt em{font-style:normal;font-size:10px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#8f1d24;background:#f8eced;border-radius:99px;padding:2px 8px;justify-self:start}
.ah-gt b{font-size:16px;color:#3a2a2b;line-height:1.25}.ah-gt small{font-size:12.5px;color:#7a6a6b;line-height:1.4}
.ah-gt-go{flex:none;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:#8f1d24;color:#fff}.ah-gt-go svg{width:18px;height:18px}
"""
