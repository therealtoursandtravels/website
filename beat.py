"""'Beat my quote' (/beat-my-quote/): a customer shows a price seen elsewhere, our team tries to beat it.
Saved in service_enquiries (service = "Beat my quote") and emailed to the team. We promise to TRY, never a guaranteed lower price."""
from visa import SB_URL, SB_KEY

FAQS = [
 ("Will you always beat the price?", "No, and we will tell you plainly when we cannot. We check the same trip with our own suppliers. If our price is lower, we send it to you. If it is not, we say so and you can book where you found it."),
 ("What do you compare?", "The same flight or hotel, the same dates, the same number of travellers and the final price with all taxes and fees. For flights we also check that check-in baggage is included, because a fare without it can look cheaper than it is."),
 ("Do I have to pay anything to ask?", "No. You pay only if you like our price and decide to book."),
 ("Can the price change?", "Yes. Flight and hotel prices move through the day. Our quote tells you how long it is valid."),
]


def band(root):
    return f"""<a class="bqband" href="{root}beat-my-quote/"><span><b>Seen a lower price somewhere else?</b><em>Show us the quote. We will try to beat it.</em></span><i class="btn gold">Send my quote</i></a>"""


def beat_page(root):
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQS)
    return f"""<section class="hero"><div class="wrap"><div><div class="crumbs"><a href="{root}">Home</a> › Beat my quote</div><h1>Seen a lower price? Show us.</h1><p>We will check the same trip and try to beat it.</p></div></div></section>
<section class="bqsec"><div class="wrap bqwrap">
<form class="sform" id="bqForm" novalidate>
<fieldset class="bqkind"><legend>What did you find?</legend>
<label><input type="radio" name="kind" value="Flight" checked><span>Flight</span></label><label><input type="radio" name="kind" value="Hotel"><span>Hotel</span></label><label><input type="radio" name="kind" value="Holiday package"><span>Holiday package</span></label><label><input type="radio" name="kind" value="Cruise"><span>Cruise</span></label></fieldset>
<label><span id="bqWhereL">From and to</span><input name="dest" required maxlength="120" placeholder="e.g. Mumbai to Dubai" autocomplete="off"></label>
<div class="sf-row"><label><span id="bqD1">Departure date</span><input name="d1" type="date" required></label>
<label><span id="bqD2">Return date (if any)</span><input name="d2" type="date"></label>
<label>Travellers<input name="trav" type="number" min="1" max="500" value="2" required></label></div>
<div class="sf-row"><label>Price you found (₹)<input name="price" inputmode="numeric" required maxlength="12" placeholder="e.g. 18,500" autocomplete="off"></label>
<label>This price is<select name="per"><option value="total for everyone">Total for everyone</option><option value="per person">Per person</option></select></label>
<label>Where did you see it?<select name="site"><option value="">Choose…</option><option>MakeMyTrip</option><option>Goibibo</option><option>Cleartrip</option><option>Airline or hotel website</option><option>Another travel agent</option><option>Other</option></select></label></div>
<label><span id="bqInfoL">Airline, flight number or time (if you have it)</span><textarea name="notes" maxlength="500" rows="2" id="bqInfo" placeholder="e.g. IndiGo, 7:15 am, 15 kg baggage included"></textarea></label>
<div class="sf-row"><label>Your name<input name="name" maxlength="120" autocomplete="name"></label>
<label>Mobile or email<input name="contact" required maxlength="160" placeholder="Where should we send our price?" autocomplete="tel"></label></div>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn gold" type="submit">Send my quote</button>
<p class="vmsg sf-msg" role="status" aria-live="polite"></p>
<p class="vpriv">We use your details only to reply to this request. <a href="{root}privacy-policy/">Privacy Policy</a></p>
</form>
<aside class="bqside"><h2>How it works</h2><ol><li><b>Send the price you found.</b> A screenshot helps too. You can add it on WhatsApp after this form.</li><li><b>We check the same trip.</b> Same dates, same travellers, with taxes and baggage.</li><li><b>You get our answer.</b> If our price is lower, book with us. If it is not, we will tell you.</li></ol>
<p>Rather talk? Call or WhatsApp <a href="tel:+919843121212">98431 21212</a>, any time.</p></aside>
</div></section>
<section class="alt"><div class="wrap faq" style="max-width:860px"><h2>Good to know</h2>{faq}</div></section>
<script>(function(){{
const f=document.getElementById('bqForm'),m=f.querySelector('.sf-msg'),$=i=>document.getElementById(i),today=new Date(Date.now()+330*6e4).toISOString().slice(0,10);f.d1.min=f.d2.min=today;
const T={{'Flight':['From and to','e.g. Mumbai to Dubai','Departure date','Return date (if any)','Airline, flight number or time (if you have it)','e.g. IndiGo, 7:15 am, 15 kg baggage included'],
'Hotel':['Hotel name and city','e.g. hotel name, Goa','Check-in','Check-out','Room type and meals (if you have them)','e.g. deluxe room with breakfast, 1 room'],
'Holiday package':['Destination','e.g. Kerala, 5 nights','Start date','End date','What is included?','e.g. flights, 4 star hotels, breakfast, sightseeing'],
'Cruise':['Cruise and route','e.g. Mumbai to Goa, 2 nights','Sailing date','Return date','Cabin type and what is included','e.g. balcony cabin, all meals']}};
function kind(){{return f.querySelector('input[name=kind]:checked').value;}}
function lab(){{const t=T[kind()];$('bqWhereL').textContent=t[0];f.dest.placeholder=t[1];$('bqD1').textContent=t[2];$('bqD2').textContent=t[3];$('bqInfoL').textContent=t[4];$('bqInfo').placeholder=t[5];}}
f.querySelectorAll('input[name=kind]').forEach(r=>r.addEventListener('change',lab));
const k=new URLSearchParams(location.search).get('kind');if(k){{const r=[...f.querySelectorAll('input[name=kind]')].find(x=>x.value.toLowerCase().startsWith(k.toLowerCase()));if(r)r.checked=true;}}lab();
f.d1.addEventListener('change',()=>{{f.d2.min=f.d1.value||today;if(f.d2.value&&f.d2.value<f.d1.value)f.d2.value='';}});
const dt=s=>new Date(s+'T00:00').toLocaleDateString('en-IN',{{day:'numeric',month:'short',year:'numeric'}});
f.addEventListener('submit',async e=>{{e.preventDefault();m.className='vmsg sf-msg';
 if(f.company_website.value){{m.textContent='Thank you. We have received your quote.';m.classList.add('ok');return;}}
 const c=f.contact.value.trim(),isEmail=/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(c),dg=c.replace(/[^0-9]/g,''),isPhone=!isEmail&&(c.startsWith('+')?dg.length>=8&&dg.length<=15:dg.length>=10&&dg.length<=13);
 const dest=f.dest.value.trim(),price=parseInt(f.price.value.replace(/\\.\\d*$/,'').replace(/[^0-9]/g,''))||0,trav=parseInt(f.trav.value)||0;
 let er='',at=null;if(dest.length<2){{er='Please fill in "'+T[kind()][0]+'".';at=f.dest;}}else if(!f.d1.value||f.d1.value<today){{er='Please choose the travel date.';at=f.d1;}}else if(trav<1||trav>500){{er='Please enter the number of travellers.';at=f.trav;}}else if(price<100){{er='Please enter the price you found, in rupees.';at=f.price;}}else if(!isEmail&&!isPhone){{er='Please enter a valid mobile number or email so we can send you our price.';at=f.contact;}}
 if(er){{m.textContent=er;m.classList.add('err');at.focus();return;}}
 const id=crypto.randomUUID?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,ch=>{{const r=Math.random()*16|0;return (ch=='x'?r:(r&3|8)).toString(16);}}),ref='BQ-'+id.slice(0,6).toUpperCase();
 const info=[kind(),'Dates: '+dt(f.d1.value)+(f.d2.value?' to '+dt(f.d2.value):''),'Price found: ₹'+price.toLocaleString('en-IN')+' '+f.per.value,f.site.value?'Seen on: '+f.site.value:'',f.notes.value.trim()].filter(Boolean),name=f.name.value.trim();
 const row={{id,service:'Beat my quote',destination:dest.slice(0,120),travel_month:new Date(f.d1.value+'T00:00').toLocaleDateString('en-IN',{{month:'long',year:'numeric'}}),travellers:trav,full_name:name||null,phone:isPhone?dg.slice(0,20):null,email:isEmail?c:null,notes:info.join(' | ').slice(0,2000)}};
 const b=f.querySelector('button[type=submit]'),old=b.textContent;b.disabled=true;m.textContent='Sending your quote…';
 try{{const r=await fetch('{SB_URL}/rest/v1/service_enquiries',{{method:'POST',headers:{{apikey:'{SB_KEY}',Authorization:'Bearer '+(window.RTT_TOKEN||'{SB_KEY}'),'Content-Type':'application/json',Prefer:'return=minimal'}},body:JSON.stringify(row)}});if(!r.ok)throw 0;}}
 catch(_){{b.disabled=false;m.textContent='Sorry, that did not go through. Please try again, or WhatsApp your quote to 98431 21212.';m.classList.add('err');return;}}
 const lines=['Beat my quote ('+ref+')',dest,...info,'Travellers: '+trav,name?'Name: '+name:'','Contact: '+c].filter(Boolean);
 try{{const o={{_subject:'Beat my quote '+ref+' – '+(name||c),message:lines.join('\\n'),_replyto:isEmail?c:'',_template:'table',_captcha:'false',source:location.href}};fetch('https://formsubmit.co/ajax/enquiry@therealtoursandtravels.com',{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify(o)}}).catch(()=>{{}});}}catch(_){{}}
 m.innerHTML='<b>We have your quote. Your reference is '+ref+'.</b> We will check the same trip and reply to you. Have a screenshot? <a class="btn outline" style="margin-top:10px" target="_blank" rel="noopener">Send it on WhatsApp</a>';m.querySelector('a').href='https://wa.me/919843121212?text='+encodeURIComponent(lines.join('\\n'));
 m.classList.add('ok');b.textContent='Sent';f.addEventListener('input',()=>{{b.disabled=false;b.textContent=old;}},{{once:true}});
}});}})();</script>"""


CSS = """
.bqsec{padding-top:26px!important}.bqwrap{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:28px;align-items:start}
.bqkind{border:0;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}.bqkind legend{font-size:13px;font-weight:600;color:var(--muted);margin-bottom:6px;padding:0}
.sform .bqkind label{display:block;position:relative}.bqkind input{position:absolute;opacity:0;inset:0;width:100%!important;height:100%;cursor:pointer}
.bqkind span{display:block;padding:9px 18px;border:1px solid var(--line);border-radius:999px;font:500 15px 'Jost',sans-serif;color:var(--ink);background:#fff}.bqkind input:checked+span{background:#9b3a3f;border-color:#9b3a3f;color:#fff}.bqkind input:focus-visible+span{outline:2px solid #9b3a3f;outline-offset:2px}
.bqside{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px 24px}.bqside h2{font-size:24px;margin:0 0 12px}.bqside ol{margin:0;padding-left:20px;display:grid;gap:12px;color:var(--muted)}.bqside li b{color:var(--ink)}.bqside p{margin:18px 0 0;padding-top:16px;border-top:1px solid var(--line)}
.bqband{display:flex;align-items:center;justify-content:space-between;gap:16px 24px;flex-wrap:wrap;margin:16px 0;padding:18px 22px;border-radius:16px;background:#f4eae7;border:1px solid #e6d3cf;text-decoration:none;color:var(--ink)}.bqband b{display:block;font-family:'Playfair Display',serif;font-size:22px;line-height:1.25}.bqband em{font-style:normal;color:#5c5254;font-size:15.5px}.bqband .btn{font-style:normal;background:#9b3a3f;border-color:#9b3a3f;box-shadow:none;padding:10px 20px;font-size:15px}
@media(max-width:900px){.bqwrap{grid-template-columns:1fr}}
"""
