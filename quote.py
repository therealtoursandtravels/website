"""Tour pages (/tours/<slug>/): photo banner + short 'Get my price' form at the top of the page.
Saved in service_enquiries (service = "<place> tour") and emailed to the team. No prices are shown or promised."""
from html import escape as E
from visa import SB_URL, SB_KEY

# page slug -> (photo img/h-<key>, what the photo shows). The photo must really be from that place.
PHOTO = {
 "kashmir-tour-package": ("kashmir", "Gulmarg gondola over the snow, Kashmir"),
 "kerala-tour-package": ("kerala", "Houseboat on the Kerala backwaters"),
 "manali-tour-package": ("manali", "Paraglider over the snow in Solang Valley, Manali"),
 "leh-ladakh-tour-package": ("ladakh", "Pangong Lake, Ladakh"),
 "goa-tour-package": ("goa", "Palm trees along a beach in Goa"),
 "rajasthan-tour-package": ("udaipur", "City Palace on Lake Pichola, Udaipur"),
 "andaman-tour-package": ("andaman", "Beach on Havelock Island, Andaman"),
 "char-dham-yatra-package": ("yatra", "Kedarnath temple, Uttarakhand"),
 "jain-yatra-package": ("jain", "Carved Jain temple in India"),
 "dubai-tour-package": ("dubai", "Dubai skyline with the Burj Khalifa"),
 "thailand-tour-package": ("thailand", "Longtail boats in Pileh Lagoon, Phi Phi Islands, Thailand"),
 "bali-tour-package": ("bali", "Rice terraces near Ubud, Bali"),
 "singapore-tour-package": ("singapore", "Marina Bay, Singapore, in the evening"),
 "maldives-tour-package": ("maldives", "Water villas in the Maldives"),
 "europe-tour-package": ("swiss", "Lakeside village in Switzerland"),
 "sri-lanka-tour-package": ("srilanka", "Train on the Nine Arches Bridge, Ella, Sri Lanka"),
}

# page slug -> (line under the heading, question for this place, answers)
ASK = {
 "kashmir-tour-package": ("Snow, shikaras and meadows, at your family's pace.", "What do you want most from Kashmir?", ["Snow and the Gulmarg gondola", "Tulips and gardens", "Houseboat and Dal Lake", "A bit of everything"]),
 "kerala-tour-package": ("Hills, backwaters and beaches in one easy loop.", "Do you want a night on a houseboat?", ["Yes, one night", "Day cruise only", "No houseboat"]),
 "manali-tour-package": ("Mountain air, pine forests and snow in season.", "How will you reach Manali?", ["Flight and cab", "Volvo bus", "Train and cab", "Not decided"]),
 "leh-ladakh-tour-package": ("High passes and blue lakes, with time to adjust to the height.", "How do you want to travel in Ladakh?", ["Private car", "Bike trip", "Small group", "Please suggest"]),
 "goa-tour-package": ("Beaches, old churches and slow evenings.", "Which Goa do you like?", ["North Goa, lively", "South Goa, quiet", "Both"]),
 "rajasthan-tour-package": ("Forts, lakes and desert nights, city by city.", "Which cities matter most?", ["Jaipur and Udaipur", "Jaisalmer and the desert", "The full circuit"]),
 "andaman-tour-package": ("Clear water, white sand and short ferry rides.", "Which activity should we plan for?", ["Scuba diving", "Snorkelling", "Beaches only", "Not sure yet"]),
 "char-dham-yatra-package": ("Four dhams, planned with care for elders.", "How do you want to do the yatra?", ["By road", "By helicopter", "One or two dhams only", "Please suggest"]),
 "jain-yatra-package": ("Our own Maharaj cooks pure Jain food throughout.", "Will anyone need a doli?", ["No", "Yes, one person", "Yes, two or more"]),
 "dubai-tour-package": ("City lights, desert evenings and family days out.", "What is the trip for?", ["Family holiday", "Couple", "Shopping", "Friends or office group"]),
 "thailand-tour-package": ("Islands, temples and markets for every kind of family.", "Which part of Thailand?", ["Bangkok and Pattaya", "Phuket and Krabi", "All of them", "Please suggest"]),
 "bali-tour-package": ("Rice terraces, temples and quiet villas.", "Where would you like to stay?", ["Ubud, greenery", "Seminyak or Kuta, beach", "A private pool villa", "A mix"]),
 "singapore-tour-package": ("Theme parks and gardens in a city that is easy with children.", "Add a second stop?", ["Singapore only", "Add a cruise", "Add Malaysia", "Add Bali"]),
 "maldives-tour-package": ("One island, one resort and the sea at your door.", "Which room do you prefer?", ["Water villa", "Beach villa", "Two nights of each"]),
 "europe-tour-package": ("Swiss mountains and Paris evenings in one trip.", "Is your Schengen visa ready?", ["Yes, valid visa", "No, need help", "Not sure"]),
 "sri-lanka-tour-package": ("Hill trains, tea country and beaches, close to home.", "What interests you most?", ["Ramayana sites", "Hills and train ride", "Beaches", "Wildlife"]),
}


def hero(d, root):
    k, alt = PHOTO[d["slug"]]
    w = d["name"] if d["name"].endswith(("Yatra", "Maharaj")) else d["name"] + " Tour"
    return f"""<section class="thero"><img src="{root}img/h-{k}.jpg" alt="{E(alt)}" width="1600" height="1000" fetchpriority="high"><div class="wrap"><div class="crumbs"><a href="{root}">Home</a> › <a href="{root}holiday-packages/">Holiday Packages</a> › {E(d['name'])}</div>
<h1>{E(w)} Package</h1><p>{E(d['nights'])}. {E(ASK[d['slug']][0])}</p></div></section>"""


def form(d, root, wa):
    n = d["name"]
    short = n.split(" (")[0].replace(" with Maharaj", "")
    return f"""<form class="sform tq" id="tqForm" data-place="{E(n)}" novalidate><h2>Get your {E(short)} price</h2><p class="meta">A few details. We reply with an itinerary and a price.</p>
<label>When do you want to travel?<input name="d1" type="date" required></label>
<label>Travellers<input name="trav" type="number" min="1" max="500" value="2" inputmode="numeric" required></label>
<label>{E(ASK[d["slug"]][1])}<select name="pref" data-q="{E(ASK[d["slug"]][1])}"><option value="">Choose (optional)</option>{"".join(f"<option>{E(o)}</option>" for o in ASK[d["slug"]][2])}</select></label>
<label>Mobile or email<input name="contact" required maxlength="160" placeholder="Where should we send it?" autocomplete="tel"></label>
<label>Your name (optional)<input name="name" maxlength="120" autocomplete="name"></label>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn gold" type="submit">Get my price</button>
<p class="vmsg sf-msg" role="status" aria-live="polite"></p>
<p class="tq-alt"><a href="{wa}" target="_blank" rel="noopener">WhatsApp us</a><a href="tel:+919843121212">Call 98431 21212</a><a href="{root}customize-your-package/">Plan it day by day</a></p>
<p class="vpriv">We use your details only to reply to this request. <a href="{root}privacy-policy/">Privacy Policy</a></p></form>
<a class="btn gold tq-bar" href="#tqForm">Get my {E(short)} price</a>"""


JS = """<script>(function(){
var f=document.getElementById('tqForm'),m=f.querySelector('.sf-msg'),bar=document.querySelector('.tq-bar'),today=new Date(Date.now()+330*6e4).toISOString().slice(0,10),place=f.dataset.place;f.d1.min=today;
if(window.IntersectionObserver)new IntersectionObserver(function(x){var r=x[0];bar.classList.toggle('on',!r.isIntersecting&&r.boundingClientRect.bottom<0);}).observe(f);
bar.addEventListener('click',function(){setTimeout(function(){f.d1.focus({preventScroll:true});},500);});
f.addEventListener('submit',async function(e){e.preventDefault();m.className='vmsg sf-msg';
 if(f.company_website.value){m.textContent='Thank you. We have your request.';m.classList.add('ok');return;}
 var c=f.contact.value.trim(),isEmail=/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(c),dg=c.replace(/[^0-9]/g,''),isPhone=!isEmail&&(c[0]==='+'?dg.length>=8&&dg.length<=15:dg.length>=10&&dg.length<=13),trav=parseInt(f.trav.value)||0,er='',at;
 if(!f.d1.value||f.d1.value<today){er='Please choose your travel date. A rough date is fine.';at=f.d1;}else if(trav<1||trav>500){er='Please enter the number of travellers.';at=f.trav;}else if(!isEmail&&!isPhone){er='Please enter a valid mobile number or email so we can reply.';at=f.contact;}
 if(er){m.textContent=er;m.classList.add('err');at.focus();return;}
 var id=window.crypto&&crypto.randomUUID?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,function(h){var r=Math.random()*16|0;return (h==='x'?r:(r&3|8)).toString(16);}),ref='TQ-'+id.slice(0,6).toUpperCase(),d=new Date(f.d1.value+'T00:00'),when=d.toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'}),name=f.name.value.trim(),pf=f.pref.value?f.pref.dataset.q+' '+f.pref.value:'';
 var row={id:id,service:(place+' tour').slice(0,60),destination:place,travel_month:d.toLocaleDateString('en-IN',{month:'long',year:'numeric'}),travellers:trav,full_name:name||null,phone:isPhone?dg.slice(0,20):null,email:isEmail?c:null,notes:'Travel date: '+when+(pf?' | '+pf:'')+' | From page: '+location.pathname};
 var b=f.querySelector('button[type=submit]'),old=b.textContent;b.disabled=true;m.textContent='Sending your request…';
 try{var r=await fetch('SB_URL/rest/v1/service_enquiries',{method:'POST',headers:{apikey:'SB_KEY',Authorization:'Bearer '+(window.RTT_TOKEN||'SB_KEY'),'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify(row)});if(!r.ok)throw 0;}
 catch(_){b.disabled=false;m.textContent='Sorry, that did not go through. Please try again, or WhatsApp us on 98431 21212.';m.classList.add('err');return;}
 var L=[place+' tour price request ('+ref+')','Travel date: '+when,'Travellers: '+trav,pf,name?'Name: '+name:'','Contact: '+c].filter(Boolean);
 try{fetch('https://formsubmit.co/ajax/enquiry@therealtoursandtravels.com',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({_subject:place+' tour enquiry '+ref+' – '+(name||c),message:L.join('\\n'),_replyto:isEmail?c:'',_template:'table',_captcha:'false',source:location.href})}).catch(function(){});}catch(_){}
 m.innerHTML='<b>We have your request. Your reference is '+ref+'.</b> We will reply with an itinerary and a price. <a target="_blank" rel="noopener">Add more details on WhatsApp</a>';m.querySelector('a').href='https://wa.me/919843121212?text='+encodeURIComponent(L.join('\\n'));m.classList.add('ok');b.textContent='Sent';
 f.addEventListener('input',function(){b.disabled=false;b.textContent=old;},{once:true});
});})();</script>""".replace("SB_URL", SB_URL).replace("SB_KEY", SB_KEY)

CSS = """
.thero{position:relative;overflow:hidden;padding:0!important;background:#3a3234;min-height:390px;display:flex;align-items:flex-end}
.thero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.thero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(30,24,26,.28) 0,rgba(30,24,26,.05) 35%,rgba(30,24,26,.78) 100%)}
.thero .wrap{position:relative;z-index:1;width:100%;padding-top:150px;padding-bottom:30px}.thero h1{color:#fff;margin:4px 0 6px;font-size:clamp(32px,4.6vw,54px);line-height:1.1;text-wrap:balance}.thero p{color:#fff;margin:0;font-size:18px}.thero .crumbs,.thero .crumbs a{color:#f6efec}
.thero+div{padding-top:14px!important}
.tgrid.tq-on{grid-template-columns:minmax(0,1fr) 350px}
.tq{border-top-color:#9b3a3f;box-shadow:0 12px 30px rgba(60,20,25,.08)}.tq h2{font-size:24px!important;margin:0!important;line-height:1.2}.tq>.meta{margin:0}.sform.tq button{justify-self:stretch;justify-content:center;text-align:center;background:#9b3a3f;border-color:#9b3a3f;box-shadow:none}
.tq-alt{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0}.tq-alt a{color:#9b3a3f;font-weight:600;padding:6px 0;font-size:15px}.tq .vpriv{margin:0}.tq .hp{position:absolute;left:-9999px}
.btn.tq-bar{display:none}
@media(max-width:900px){.thero{min-height:300px}.thero .wrap{padding-top:120px;padding-bottom:20px}.tgrid.tq-on{grid-template-columns:minmax(0,1fr)}.tq-on .tside{order:-1}
.tq-bar{position:fixed;left:14px;right:88px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:60;justify-content:center;text-align:center;background:#9b3a3f!important;border-color:#9b3a3f!important;box-shadow:0 8px 22px rgba(40,20,22,.3)!important}.tq-bar.on{display:flex}
html.is-app .tq-bar{bottom:calc(84px + env(safe-area-inset-bottom))}}
"""
