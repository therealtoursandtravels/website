/* The Real Tours and Travels – voice assistant (browser speech, no paid service) */
(function(){
if(window.__rttVoice)return;window.__rttVoice=1;
var SB='https://byvytpxqqgjschknqpms.supabase.co',KEY='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJ5dnl0cHhxcWdqc2Noa25xcG1zIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTQ5MzM0NDMsImV4cCI6MjExMDUwOTQ0M30.AyJHMAk3jHQM7GahMLLxxWYT0-mr5SUnzrhAm0J2ZGA';
var PHONE='98431 21212',PHONE_RAW='+919843121212',WA='919843121212',EMAIL='enquiry@therealtoursandtravels.com';
var d=document,de=d.documentElement;

/* ---------- styles ---------- */
var css=''+
'.vx-fab{position:fixed;right:20px;bottom:90px;z-index:61;width:56px;height:56px;border-radius:50%;border:0;cursor:pointer;display:grid;place-items:center;color:#fff;background:linear-gradient(145deg,#a8262d,#6f1a1f);box-shadow:0 10px 26px rgba(111,26,31,.35),inset 0 1px 0 rgba(255,255,255,.18);transition:transform .2s,opacity .2s;-webkit-tap-highlight-color:transparent}'+
'.vx-fab:hover{transform:translateY(-2px) scale(1.04)}.vx-fab:focus-visible{outline:3px solid #e9c9cb;outline-offset:3px}'+
'.vx-fab svg{width:25px;height:25px}'+
'.vx-fab::before{content:"";position:absolute;inset:0;border-radius:50%;border:2px solid rgba(168,38,45,.45);animation:vxRing 3.2s ease-out infinite;pointer-events:none}'+
'.vx-fab.tuck{opacity:0;pointer-events:none}.vx-fab.hide{display:none}'+
'.vx-tip{position:fixed;right:86px;bottom:101px;z-index:61;background:#fff;color:#2a2223;font:600 13.5px Jost,system-ui,sans-serif;padding:8px 14px;border-radius:999px;box-shadow:0 8px 22px rgba(0,0,0,.12);border:1px solid #efe4e5;white-space:nowrap;opacity:0;transform:translateX(8px);transition:opacity .25s,transform .25s;pointer-events:none}'+
'.vx-tip.on{opacity:1;transform:none}'+
'@keyframes vxRing{0%{transform:scale(1);opacity:.9}70%,100%{transform:scale(1.45);opacity:0}}'+
'.vx-back{position:fixed;inset:0;z-index:98;background:rgba(30,18,20,.38);opacity:0;transition:opacity .25s;pointer-events:none}'+
'.vx-back.on{opacity:1;pointer-events:auto}'+
'.vx-pan{position:fixed;right:20px;bottom:90px;z-index:99;width:384px;height:min(610px,calc(100vh - 120px));display:flex;flex-direction:column;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 30px 70px rgba(40,15,18,.28);border:1px solid #efe4e5;font-family:Jost,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#2a2223;opacity:0;transform:translateY(18px) scale(.97);transform-origin:bottom right;transition:opacity .25s ease,transform .25s ease;visibility:hidden}'+
'.vx-pan.on{opacity:1;transform:none;visibility:visible}'+
'.vx-hd{position:relative;padding:16px 16px 18px;background:linear-gradient(135deg,#8f1d24 0%,#5c171b 100%);color:#fff;display:flex;align-items:center;gap:12px}'+
'.vx-hd::after{content:"";position:absolute;right:-40px;top:-60px;width:180px;height:180px;border-radius:50%;background:rgba(255,255,255,.06);pointer-events:none}'+
'.vx-av{flex:none;width:44px;height:44px;border-radius:50%;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);display:grid;place-items:center}'+
'.vx-av svg{width:22px;height:22px}'+
'.vx-tt{flex:1;min-width:0;line-height:1.25}.vx-tt b{display:block;font:600 17px "Playfair Display",Georgia,serif;letter-spacing:.2px}'+
'.vx-tt small{display:flex;align-items:center;gap:6px;font-size:12.5px;opacity:.85}.vx-tt small i{width:7px;height:7px;border-radius:50%;background:#7fd18b;display:inline-block}'+
'.vx-ib{position:relative;z-index:1;flex:none;width:36px;height:36px;border-radius:50%;border:0;background:rgba(255,255,255,.12);color:#fff;cursor:pointer;display:grid;place-items:center}'+
'.vx-ib:hover{background:rgba(255,255,255,.22)}.vx-ib svg{width:18px;height:18px}'+
'.vx-log{flex:1;overflow-y:auto;padding:16px 14px 8px;background:#faf7f7;display:flex;flex-direction:column;gap:10px;overscroll-behavior:contain}'+
'.vx-m{max-width:86%;padding:10px 13px;border-radius:16px;font-size:14.5px;line-height:1.5;white-space:pre-line;word-wrap:break-word;animation:vxIn .25s ease}'+
'.vx-b{align-self:flex-start;background:#fff;border:1px solid #efe4e5;border-bottom-left-radius:5px;box-shadow:0 2px 6px rgba(60,25,30,.04)}'+
'.vx-u{align-self:flex-end;background:#8f1d24;color:#fff;border-bottom-right-radius:5px}'+
'.vx-ln{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}'+
'.vx-ln a{display:inline-flex;align-items:center;gap:4px;font-size:13px;font-weight:600;color:#8f1d24;text-decoration:none;background:#f8eeee;border-radius:999px;padding:5px 11px}'+
'.vx-ln a:hover{background:#f1e0e1}'+
'.vx-ty{align-self:flex-start;display:flex;gap:4px;padding:12px 14px;background:#fff;border:1px solid #efe4e5;border-radius:16px;border-bottom-left-radius:5px}'+
'.vx-ty i{width:6px;height:6px;border-radius:50%;background:#c9a9ab;animation:vxDot 1s infinite}.vx-ty i:nth-child(2){animation-delay:.15s}.vx-ty i:nth-child(3){animation-delay:.3s}'+
'@keyframes vxDot{0%,60%,100%{transform:none;opacity:.5}30%{transform:translateY(-4px);opacity:1}}'+
'@keyframes vxIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}'+
'.vx-ch{display:flex;gap:7px;overflow-x:auto;padding:10px 14px 4px;background:#faf7f7;scrollbar-width:none}.vx-ch::-webkit-scrollbar{display:none}'+
'.vx-ch button{flex:none;border:1px solid #e6d6d8;background:#fff;color:#4a3d3e;border-radius:999px;padding:6px 12px;font:500 13px Jost,system-ui,sans-serif;cursor:pointer;white-space:nowrap}'+
'.vx-ch button:hover{border-color:#8f1d24;color:#8f1d24}'+
'.vx-st{height:22px;display:flex;align-items:center;justify-content:center;gap:8px;font-size:12px;color:#8a7c7d;background:#faf7f7}'+
'.vx-eq{display:none;gap:3px;align-items:center;height:14px}.vx-eq i{width:3px;height:100%;background:#8f1d24;border-radius:2px;animation:vxEq .8s ease-in-out infinite}'+
'.vx-eq i:nth-child(2){animation-delay:.1s}.vx-eq i:nth-child(3){animation-delay:.2s}.vx-eq i:nth-child(4){animation-delay:.3s}'+
'.vx-st.live .vx-eq{display:flex}@keyframes vxEq{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}'+
'.vx-ft{display:flex;align-items:center;gap:8px;padding:10px 12px calc(12px + env(safe-area-inset-bottom));border-top:1px solid #f1e8e8;background:#fff}'+
'.vx-in{flex:1;min-width:0;border:1px solid #e6d6d8;border-radius:999px;padding:11px 16px;font:400 15px Jost,system-ui,sans-serif;color:#2a2223;outline:none;background:#fff}'+
'.vx-in:focus{border-color:#8f1d24}'+
'.vx-sd{flex:none;width:42px;height:42px;border-radius:50%;border:1px solid #e6d6d8;background:#fff;color:#8f1d24;cursor:pointer;display:grid;place-items:center}.vx-sd svg{width:18px;height:18px}'+
'.vx-mc{flex:none;width:50px;height:50px;border-radius:50%;border:0;cursor:pointer;color:#fff;background:linear-gradient(145deg,#a8262d,#6f1a1f);display:grid;place-items:center;box-shadow:0 6px 16px rgba(111,26,31,.3);transition:transform .15s}'+
'.vx-mc svg{width:22px;height:22px}.vx-mc:active{transform:scale(.94)}'+
'.vx-mc.on{animation:vxPulse 1.1s infinite}@keyframes vxPulse{0%{box-shadow:0 0 0 0 rgba(168,38,45,.5)}100%{box-shadow:0 0 0 16px rgba(168,38,45,0)}}'+
'.vx-ok{display:inline-flex;margin-top:8px;align-items:center;gap:6px;font-weight:600;font-size:13.5px;color:#fff;background:#25D366;border-radius:999px;padding:7px 14px;text-decoration:none}'+
'body.vx-lock{overflow:hidden}'+
'@media(max-width:700px){.vx-fab{width:50px;height:50px;right:12px;bottom:76px}.vx-fab svg{width:22px;height:22px}.vx-tip{right:72px;bottom:86px}'+
'.vx-pan{left:0;right:0;bottom:0;width:auto;height:min(84vh,680px);height:min(84dvh,680px);border-radius:24px 24px 0 0;border:0;transform:translateY(100%);transform-origin:bottom center}'+
'.vx-pan.on{transform:none}.vx-hd{padding-top:20px}.vx-hd::before{content:"";position:absolute;left:50%;top:7px;width:40px;height:4px;margin-left:-20px;border-radius:4px;background:rgba(255,255,255,.35)}'+
'.vx-m{font-size:15px}}'+
'html.is-app .vx-fab{right:14px;bottom:calc(78px + env(safe-area-inset-bottom))}html.is-app .vx-tip{display:none}'+
'html.splash-on .vx-fab,html.splash-on .vx-tip{display:none}'+
'@media print{.vx-fab,.vx-tip,.vx-pan,.vx-back{display:none!important}}'+
'@media(prefers-reduced-motion:reduce){.vx-fab::before,.vx-mc.on{animation:none}.vx-pan,.vx-fab{transition:none}}';
css+='.vx-lg{display:flex;gap:6px;padding:8px 12px;background:#fff;border-bottom:1px solid #efe4e5;overflow-x:auto;scrollbar-width:none}.vx-lg::-webkit-scrollbar{display:none}'+
'.vx-lg button{flex:none;border:1px solid #e9dcdd;background:#fff;color:#5c171b;border-radius:999px;padding:4px 12px;font:500 13px Jost,system-ui,sans-serif;cursor:pointer}'+
'.vx-lg button[aria-pressed="true"]{background:#8f1d24;border-color:#8f1d24;color:#fff}';
var st=d.createElement('style');st.textContent=css;d.head.appendChild(st);

/* ---------- icons ---------- */
var I={
mic:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="2.5" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3.5"/></svg>',
wave:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 10v4M8 7v10M12 4v16M16 7v10M20 10v4"/></svg>',
x:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
snd:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></svg>',
mute:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="m22 9-6 6M16 9l6 6"/></svg>',
send:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12 20 4l-6 16-3-7z"/></svg>'
};

/* ---------- languages: English, Hindi, Marathi, Gujarati (texts in /js/jaya-i18n.json) ---------- */
var LANGS=[['en','English','en-IN'],['hi','हिंदी','hi-IN'],['mr','मराठी','mr-IN'],['gu','ગુજરાતી','gu-IN']],TR={},LG='en';
try{LG=localStorage.getItem('rtt_vx_lang')||'';}catch(_){}
if(!/^(en|hi|mr|gu)$/.test(LG)){var nl=(navigator.language||'').slice(0,2);LG=/^(hi|mr|gu)$/.test(nl)?nl:'en';}
function T(s,v){var t=(LG!=='en'&&TR[LG]&&TR[LG][s])||s;if(v)t=t.replace(/\{(\w+)\}/g,function(_,k){return v[k]!=null?v[k]:'';});return t;}
var i18nP=null;function loadI18n(){if(!i18nP)i18nP=fetch('/js/jaya-i18n.json?v=a866267f').then(function(r){return r.json();}).then(function(j){
 TR=j.t||{};var k=j.k||{};KB.forEach(function(it){if(k[it.id])it.k=it.k.concat(k[it.id]);});
 var a=j.a||{};DESTS.forEach(function(x){if(a[x.n])x.a=x.a.concat(a[x.n]);});}).catch(function(){});return i18nP;}

/* ---------- knowledge ---------- */
var L=function(t,h){return {t:t,h:h};};
var KB=[
{id:'hi',k:['hello','hi','hey','hii','namaste','namaskar','good morning','good afternoon','good evening','jai jinendra','नमस्ते','हेलो'],
 a:'Namaste! I can help you with holidays in India and abroad, flights and hotels, passport and visa documents, travel insurance, yatras and group tours. What are you planning?'},
{id:'svc',k:['services','service','what do you do','what do you offer','offer','help me','options','सर्विस'],
 a:'We take care of all your travel needs: domestic and international holidays, flights, hotels and cruises, passport and visa assistance, travel insurance, forex cards, cabs and transfers, yatras including Jain yatras with Maharaj, group tours, honeymoons, customised tours, and FIT and MICE tours.',
 l:[L('Holiday packages','/holiday-packages/'),L('Customise a trip','/customize-your-package/')]},
{id:'dom',k:['domestic','india','within india','mountain','mountains','hill station','hills','beach','beaches','north east','घूमना'],
 a:'We plan holidays all over India, with family-friendly hotels and private transfers. Which place do you have in mind?',
 l:[L('Domestic holidays','/domestic-holiday-packages/'),L('Weekend getaways','/weekend-getaways/')]},
{id:'intl',k:['international','abroad','foreign','overseas','outside india','विदेश'],
 a:'We plan international holidays all over the world. Which country would you like to visit?',
 l:[L('International holidays','/international-holiday-packages/'),L('Ready packages','/holiday-packages/')]},
{id:'visa',k:['visa','visas','schengen','documents for','document list','biometric','biometrics','वीज़ा','वीजा'],
 a:'Sure. For which country do you need the visa?',wantC:1,
 l:[L('Visa documents & upload','/visa/')]},
{id:'pp',k:['passport','renew','renewal','tatkal','tatkaal','pcc','police clearance','पासपोर्ट'],
 a:'We assist with fresh passports, renewals, Tatkaal, minor passports, and lost or damaged passports, as well as police clearance certificates. Keep your address proof, date of birth proof and your old passport, for renewals, ready. You can see the charges and apply on our passport page.',
 l:[L('Passport services','/passport/'),L('PCC','/police-clearance-certificate-pcc-document-services/')]},
{id:'ins',k:['insurance','insure','medical cover','cover','बीमा','इंश्योरेंस'],
 a:'Travel insurance covers medical emergencies abroad, trip cancellation, delays and lost baggage, and many countries ask for it with the visa. Tell me your destination and travel dates and we will arrange the right cover.',
 l:[L('Travel insurance','/travel-insurance/')]},
{id:'jain',k:['jain','maharaj','jain food','chovihar','palitana','shikharji','sammed shikharji','girnar','tirth','जैन','महाराज'],
 a:'We run Jain yatras with our own Maharaj, who cooks pure Jain food fresh every day, with chovihar timings respected and senior-friendly pacing. Popular yatras include Palitana, Sammed Shikharji and Girnar.',
 l:[L('Jain yatras with Maharaj','/jain-yatra-tours-with-maharaj/')]},
{id:'yatra',k:['yatra','pilgrimage','pilgrim','char dham','chardham','kedarnath','badrinath','vaishno devi','amarnath','tirupati','shirdi','dwarka','somnath','kashi','varanasi','ayodhya','temple','यात्रा','तीर्थ'],
 a:'We organise yatras such as Char Dham, Vaishno Devi, Kashi, Ayodhya and many more, with comfortable stays and careful pacing for seniors. Jain yatras with our Maharaj are also available.',
 l:[L('Yatra tours','/yatra-tours/'),L('Jain yatras','/jain-yatra-tours-with-maharaj/')]},
{id:'grp',k:['group','groups','society','community','friends trip','women only','ladies','senior','seniors','senior citizen','school','college','students','educational','ग्रुप'],
 a:'We arrange group tours for families, friends, societies and communities, plus women-only, senior citizen, and school and college tours, with a fixed itinerary and a tour escort.',
 l:[L('Group tours','/group-tours/'),L('Host a group trip','/group-trips/')]},
{id:'hm',k:['honeymoon','couple','couples','newly married','romantic','anniversary','हनीमून'],
 a:'Congratulations! We design romantic honeymoon trips in India and abroad, with handpicked stays and special touches. Tell me your preferred destination and dates.',
 l:[L('Honeymoon packages','/honeymoon-packages/')]},
{id:'wed',k:['wedding','destination wedding','marriage','family function','शादी'],
 a:'We plan destination weddings and family functions: venues, guest travel, stays, transfers and events, all handled end to end.',
 l:[L('Destination weddings','/destination-weddings-family-functions/')]},
{id:'cust',k:['customise','customize','customised','customized','tailor made','tailor-made','own itinerary','personalised','personalized','plan my trip','plan a trip'],
 a:'Every trip can be customised: your dates, hotels, sightseeing and pace. Tell us what you have in mind and our team will build the itinerary.',
 l:[L('Customise your package','/customize-your-package/')]},
{id:'mice',k:['mice','corporate','conference','incentive','fit','business travel','offsite','off-site','company trip','event'],
 a:'We handle FIT and MICE travel: meetings, incentive trips, conferences, corporate offsites and events, in India and abroad.',
 l:[L('FIT & MICE tours','/fit-mice-tours/')]},
{id:'adv',k:['trek','trekking','adventure','safari','wildlife','jungle','tiger','ranthambore','jim corbett','corbett','masai mara'],
 a:'We plan wildlife safaris in India and Africa, and adventure and trekking trips, with permits, stays and guides arranged.',
 l:[L('Wildlife safaris','/wildlife-safari-tours/'),L('Adventure & trekking','/adventure-trekking-tours/')]},
{id:'fl',k:['flight','flights','air ticket','ticket','tickets','airline','plane','hotel','hotels','resort','stay','cruise','cruises','फ्लाइट','टिकट','होटल'],
 a:'Search flights, hotels and cruises on our site, pick the option you like, and request a quote. Our team will confirm the best fare for you.',
 l:[L('Flights, hotels & cruise','/flights-hotels/')]},
{id:'car',k:['cab','cabs','taxi','car','car rental','transfer','transfers','airport pickup','airport drop','pickup','outstation','टैक्सी'],
 a:'We book airport transfers, outstation cabs and car rentals in India and abroad.',
 l:[L('Cabs & transfers','/airport-transfers-outstation-cabs/'),L('Car rental','/car-rental/')]},
{id:'fx',k:['forex','currency','foreign exchange','forex card','dollar','dollars','euro','euros','travel card','फॉरेक्स'],
 a:'Forex cards are available through our licensed forex partner. Share your destination and travel dates and we will help you get one.',
 l:[L('Forex cards','/forex/')]},
{id:'off',k:['offer','offers','discount','deal','deals','coupon','sale','ऑफर'],
 a:'You can see our latest offers and coupon codes on the offers page.',
 l:[L('Current offers','/offers/')]},
{id:'price',k:['price','prices','cost','costs','rate','rates','how much','budget','charges','fees','fee','package cost','quote','quotation','kitna','कितना','रेट','प्राइस'],
 a:'The cost depends on your dates, hotels and number of travellers, so our team will send you the best quotation. Shall I take your details? Just say yes.', lead:1},
{id:'ct',k:['contact','phone number','number','call','email','mail','whatsapp','address','office','where are you','location','timing','timings','open','नंबर','पता'],
 a:'You can call or WhatsApp us on '+PHONE+', or email '+EMAIL+'. We are available 24 hours a day, all year round. Our office is in Mulund West, Mumbai, and we serve travellers across India and abroad.',
 l:[L('Contact us','/contact/')]},
{id:'me',k:['your name','who are you','what is your name','who is this','are you a robot','are you human','jaya','aapka naam','tumhara naam','kaun ho','आपका नाम','जया'],
 a:'I am Jaya, the travel assistant of The Real Tours and Travels. I can answer your travel questions any time, and for bookings our team will call you back. How can I help you today?'},
{id:'about',k:['about','since','history','company','trust','experience'],
 a:'The Real Tours and Travels has been crafting journeys since 1981. Thousands of families have travelled with us for holidays, yatras and visas.',
 l:[L('About us','/about/')]},
{id:'ty',k:['thank you','thanks','thank','ok thanks','bye','goodbye','dhanyavad','shukriya','धन्यवाद','शुक्रिया'],
 a:'Thank you for talking to Jaya at The Real Tours and Travels. Have a wonderful day, and happy travels!'}
];
var CHIPS=['Our services','Visa documents','International holidays','Jain yatra with Maharaj','Honeymoon','Talk to our team'];

/* ---------- build UI ---------- */
function el(t,c,h){var e=d.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;}
var fab=el('button','vx-fab',I.mic);fab.type='button';fab.setAttribute('aria-label','Talk to Jaya – travel assistant');
var tip=el('div','vx-tip','🎙️ Talk to Jaya');
var back=el('div','vx-back');
var pan=el('div','vx-pan');pan.setAttribute('role','dialog');pan.setAttribute('aria-label','Jaya – travel assistant');pan.setAttribute('aria-modal','false');
pan.innerHTML='<div class="vx-hd"><div class="vx-av">'+I.wave+'</div><div class="vx-tt"><b>Jaya</b><small><i></i>Travel assistant · Online 24/7</small></div>'+
'<button type="button" class="vx-ib vx-mu" aria-label="Turn voice replies off">'+I.snd+'</button><button type="button" class="vx-ib vx-cl" aria-label="Close">'+I.x+'</button></div>'+
'<div class="vx-lg" role="group" aria-label="Language"></div><div class="vx-log" aria-live="polite"></div><div class="vx-ch"></div><div class="vx-st"><span class="vx-eq"><i></i><i></i><i></i><i></i></span><span class="vx-sx"></span></div>'+
'<form class="vx-ft" autocomplete="off"><input class="vx-in" type="text" placeholder="Type or tap the mic…" aria-label="Your message" maxlength="300" enterkeyhint="send">'+
'<button type="submit" class="vx-sd" aria-label="Send">'+I.send+'</button><button type="button" class="vx-mc" aria-label="Speak">'+I.mic+'</button></form>';
d.body.appendChild(back);d.body.appendChild(pan);d.body.appendChild(tip);d.body.appendChild(fab);
var log=pan.querySelector('.vx-log'),chips=pan.querySelector('.vx-ch'),stat=pan.querySelector('.vx-st'),sx=pan.querySelector('.vx-sx'),
 form=pan.querySelector('form'),inp=pan.querySelector('.vx-in'),mic=pan.querySelector('.vx-mc'),mu=pan.querySelector('.vx-mu');
var lgb=pan.querySelector('.vx-lg');
LANGS.forEach(function(L2){var b=el('button',null);b.type='button';b.textContent=L2[1];b.setAttribute('lang',L2[0]);b.onclick=function(){setLang(L2[0]);};lgb.appendChild(b);});
function setUI(){[].forEach.call(lgb.children,function(b){b.setAttribute('aria-pressed',b.getAttribute('lang')===LG?'true':'false');});
 inp.placeholder=T('Type or tap the mic…');pan.querySelector('.vx-tt small').innerHTML='<i></i>'+T('Travel assistant · Online 24/7');drawChips();
 if(typeof rec!=='undefined'&&rec)try{rec.lang=LANGS.filter(function(x){return x[0]===LG;})[0][2];}catch(_){}}
function setLang(l){if(l===LG)return;LG=l;try{localStorage.setItem('rtt_vx_lang',l);}catch(_){}stopTalk();lead=null;awaitYes=false;wantVisa=false;
 loadI18n().then(function(){setUI();greet();});}
function drawChips(){chips.innerHTML='';CHIPS.forEach(function(c){var b=el('button',null);b.type='button';b.textContent=T(c);b.onclick=function(){chipTap(c);};chips.appendChild(b);});}drawChips();
/* a chip always switches to its own topic, even in the middle of taking details */
function chipTap(c){if(/talk to our team/i.test(c)&&lead){addU(T(c));var Q={name:'May I know your good name?',phone:'Please tell me your 10-digit mobile number.',confirm:'Is your number correct?',need:'Where would you like to go, or which service do you need?',pax:'How many people are travelling?'};return bot(T(Q[lead.s]||'Please continue.'));}
 lead=null;awaitYes=false;wantVisa=false;handle(c,null,T(c));}

/* ---------- speech out (free browser voices). Jaya is a woman: a male voice is NEVER used ---------- */
var TTS='speechSynthesis' in window,muted=false,voice=null;
try{muted=localStorage.getItem('rtt_vx_mute')==='1';}catch(_){}
function setMu(){mu.innerHTML=muted?I.mute:I.snd;mu.setAttribute('aria-label',muted?'Turn voice replies on':'Turn voice replies off');}
setMu();
var MALE=/\bmale\b|\bman\b|rishi|prabhat|ravi\b|hemant|madhur|aarav|kunal|rehaan|arjun|en-in-x-(end|ene)|hi-in-x-(hid|hie)/i,
 FEM=/female|neerja|swara|veena|heera|kalpana|lekha|aditi|raveena|priya|ananya|kajal|aashi|kavya|isha|sangeeta|en-in-x-(ena|enc)|hi-in-x-(hia|hic)|google (हिन्दी|hindi|us english)|samantha|karen|moira|tessa|zira|jenny|aria|sonia|libby|hazel|susan|serena|victoria/i,
 sure=false; /* sure = the voice is known to be a woman's */
function pickVoice(){if(!TTS)return;var v=speechSynthesis.getVoices();if(!v.length)return;
 var id=function(x){return x.name+' '+(x.voiceURI||'');},nat=/natural|neural|online|premium|enhanced|google/i,
  ok=v.filter(function(x){return !MALE.test(id(x));}),w=function(x){return FEM.test(id(x));},
  inE=function(x){return /en[-_]IN/i.test(x.lang);},inH=function(x){return /hi[-_]IN/i.test(x.lang);},en=function(x){return /^en/i.test(x.lang);},
  tiers=[function(x){return /swara/i.test(x.name);},function(x){return inE(x)&&w(x)&&nat.test(x.name);},function(x){return inE(x)&&w(x);},
   function(x){return inH(x)&&w(x)&&nat.test(x.name);},function(x){return inH(x)&&w(x);},
   function(x){return en(x)&&w(x)&&nat.test(x.name);},function(x){return en(x)&&w(x);},
   inE,inH]; /* last two: phone does not say who is speaking (e.g. Android "English India") */
 voice=null;sure=false;
 for(var i=0;i<tiers.length&&!voice;i++){voice=ok.find(tiers[i])||null;sure=!!voice&&i<7;}}
if(TTS){pickVoice();speechSynthesis.onvoiceschanged=pickVoice;}
var speaking=false,talkT=0;
function live(on,txt){stat.classList.toggle('live',on);sx.textContent=txt||'';}
function stopTalk(){clearTimeout(talkT);agen++;try{if(AU){AU.onended=null;AU.onerror=null;AU.pause();}}catch(_){}if(TTS){speechSynthesis.cancel();}speaking=false;if(!listening)live(false);}
function spoken(t){return t.replace(/@/g,' at ').replace(/www\./g,'').replace(/98431 21212/g,'9 8 4 3 1, 2 1 2 1 2')
 .replace(/\bFIT\b/g,'F I T').replace(/\bMICE\b/g,'mice').replace(/\bPCC\b/g,'P C C').replace(/VA-([A-Z0-9]+)/g,function(_,c){return 'V A '+c.split('').join(' ');})
 .replace(/[•–→]/g,', ').replace(/\n+/g,'. ');}
/*CLIPS*/
/* Jaya speaks with the Microsoft "Swara" voice: every sentence is a ready-made recording in /audio/jaya/
   (made by tools/jaya_voice.py). Names and reference codes are shown on screen but not spoken; numbers are read digit by digit. */
function ck(s){var h=0x811c9dc5;s=String(s).replace(/\s+/g,' ').trim();for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0;}return ('0000000'+h.toString(16)).slice(-8);}
function sents(t){var out=[],cur='';for(var i=0;i<t.length;i++){var c=t.charAt(i);cur+=c;
 if('.!?'.indexOf(c)>-1){var rest=t.slice(i+1);if(/^\s*$/.test(rest)||(/^\s+["“A-Z]/.test(rest)&&!/\b(Mt|Dr|St|No|vs)\.$/.test(cur))){if(/\w/.test(cur))out.push(cur.replace(/\s+/g,' ').trim());cur='';}}}
 if(/\w/.test(cur))out.push(cur.replace(/\s+/g,' ').trim());return out;}
var DWS={en:['zero','one','two','three','four','five','six','seven','eight','nine','plus'],hi:['शून्य','एक','दो','तीन','चार','पांच','छह','सात','आठ','नौ','प्लस'],
 mr:['शून्य','एक','दोन','तीन','चार','पाच','सहा','सात','आठ','नऊ','प्लस'],gu:['શૂન્ય','એક','બે','ત્રણ','ચાર','પાંચ','છ','સાત','આઠ','નવ','પ્લસ']};
function digs(n){var w=DWS[LG]||DWS.en,o=[];String(n).replace(/[^0-9+]/g,'').split('').forEach(function(c){o.push(c==='+'?w[10]:w[+c]);});return o;}
function sents2(t){if(LG==='en')return sents(t);var out=[];String(t).replace(/[^.!?।]+(?:[.!?।]+(?=\s|$)|$)|[.!?।]+/g,function(m){if(/[^\s.!?।]/.test(m))out.push(m.replace(/\s+/g,' ').trim());});
 var o2=[];out.forEach(function(x){if(o2.length&&!/[.!?।]$/.test(o2[o2.length-1]))o2[o2.length-1]+=' '+x;else o2.push(x);});return o2;}
function plan(text,sp){var out=[];
 (sp||[text]).forEach(function(t){t=spoken(String(t)).replace(/\.(\s*\.)+/g,'.').replace(/([!?।])\s*\./g,'$1');
  if(sp&&(DWS[LG]||DWS.en).indexOf(t)>-1)return out.push(t);sents2(t).forEach(function(x){out.push(x);});});
 return out;}
/*/CLIPS*/
var AB='/audio/jaya/',AU=null,agen=0,SIL='data:audio/mpeg;base64,SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjYwLjE2LjEwMAAAAAAAAAAAAAAA//OEwAAAAAAAAAAAAEluZm8AAAAPAAAABQAAAqAAbW1tbW1tbW1tbW1tbW1tbW1tbZKSkpKSkpKSkpKSkpKSkpKSkpKStra2tra2tra2tra2tra2tra2trbb29vb29vb29vb29vb29vb29vb2///////////////////////////AAAAAExhdmM2MC4zMQAAAAAAAAAAAAAAACQEUAAAAAAAAAKgvT9A1gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA//NExAAAAANIAAAAAExBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExFMAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMu//NExKYAAANIAAAAADEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NExKwAAANIAAAAAFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NExKwAAANIAAAAAFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV';
function unlock(){try{if(!AU){AU=new Audio();AU.preload='auto';}if(!speaking){AU.src=SIL;var p=AU.play();if(p&&p.catch)p.catch(function(){});}}catch(_){}}
function say(text,done,sp){if(muted){if(done)setTimeout(done,250);return;}stopTalk();
 if(!AU){try{AU=new Audio();AU.preload='auto';}catch(_){return sayTTS(text,done);}}
 var keys=plan(text,sp),i=0,fin=false,my=++agen;if(!keys.length){if(done)setTimeout(done,250);return;}
 keys.forEach(function(k,j){if(j)try{fetch(AB+(LG==='en'?'':LG+'/')+ck(k)+'.mp3').catch(function(){});}catch(_){}});
 speaking=true;live(true,T('Speaking…'));
 function end(){if(fin||my!==agen)return;fin=true;speaking=false;if(!listening)live(false);if(done)setTimeout(done,350);}
 function fail(){if(fin||my!==agen)return;fin=true;speaking=false;if(LG==='en')sayTTS(keys.slice(i).join(' '),done);else{if(!listening)live(false);if(done)setTimeout(done,250);}}
 function next(){if(my!==agen)return;if(i>=keys.length)return end();AU.onended=function(){if(my!==agen)return;i++;setTimeout(next,90);};AU.onerror=fail;
  AU.src=AB+(LG==='en'?'':LG+'/')+ck(keys[i])+'.mp3';try{var p=AU.play();if(p&&p.catch)p.catch(fail);}catch(_){fail();}}
 next();}
function sayTTS(text,done,tries){if(!TTS||muted){if(done)setTimeout(done,250);return;}stopTalk();pickVoice();
 if(!voice){ /* voices still loading: wait a little; if no woman's voice exists, stay on text */
  if(!tries&&!speechSynthesis.getVoices().length){talkT=setTimeout(function(){sayTTS(text,done,1);},900);return;}
  if(done)setTimeout(done,250);return;}
 var parts=spoken(text).match(/[^.!?]+[.!?]*/g)||[text],fin=false;speaking=true;live(true,T('Speaking…'));
 function end(){if(fin)return;fin=true;clearTimeout(talkT);speaking=false;if(!listening)live(false);if(done)setTimeout(done,350);}
 parts.forEach(function(p,i){var u=new SpeechSynthesisUtterance(p.trim());u.voice=voice;u.lang=voice.lang;u.rate=1;u.pitch=1;
  if(i===parts.length-1){u.onend=end;u.onerror=end;}try{speechSynthesis.speak(u);}catch(_){end();}});
 talkT=setTimeout(end,1500+spoken(text).length*85);} /* some browsers never fire onend */

/* ---------- messages ---------- */
function scroll(){log.scrollTop=log.scrollHeight;}
function addU(t){var m=el('div','vx-m vx-u');m.textContent=t;log.appendChild(m);scroll();}
function addB(t,links,extra){var m=el('div','vx-m vx-b');m.appendChild(d.createTextNode(t));
 if(links&&links.length){var w=el('div','vx-ln');links.forEach(function(x){var a=el('a');a.href=x.h;a.textContent=T(x.t)+' →';w.appendChild(a);});m.appendChild(w);}
 if(extra)m.appendChild(extra);log.appendChild(m);scroll();}
function bot(t,links,extra,sp){var ty=el('div','vx-ty','<i></i><i></i><i></i>');log.appendChild(ty);scroll();
 setTimeout(function(){ty.remove();addB(t,links,extra);say(t,afterBot,sp);},420);}

/* ---------- understanding (tolerant of accents and spelling) ---------- */
function norm(s){return (' '+String(s).toLowerCase().replace(/[^\wऀ-ॿ઀-૿\s-]/g,' ').replace(/\s+/g,' ')+' ');}
function lev(a,b){if(Math.abs(a.length-b.length)>2)return 9;var p=[],i,j;for(j=0;j<=b.length;j++)p[j]=j;
 for(i=1;i<=a.length;i++){var c=[i];for(j=1;j<=b.length;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=c;}return p[b.length];}
function hit(t,k,toks){if(/[ऀ-ॿ઀-૿]/.test(k))return t.indexOf(k)>-1?2:0;
 if(t.indexOf(' '+k+' ')>-1||(k.length>4&&t.indexOf(' '+k)>-1))return 2;
 if(k.length>=5&&k.indexOf(' ')<0){var lim=k.length>=8?2:1;for(var i=0;i<toks.length;i++)if(toks[i].length>=4&&lev(toks[i],k)<=lim)return 1;}return 0;}
function scoreOf(q){var t=norm(q),toks=t.trim().split(' '),best=null,sc=0;
 KB.forEach(function(it){var s=0;it.k.forEach(function(k){var h=hit(t,k,toks);if(h)s+=(k.length+3)*(h===2?1:.7);});if(s>sc){sc=s;best=it;}});return {it:best,s:sc};}
function match(q){return scoreOf(q).it;}
var YES=/^\s*(yes|yeah|yep|ya|yah|haan|haa|han|ha|hanji|haanji|ji|ji haan|sure|ok|okay|please|of course|definitely|ho|hoy|हाँ|हां|हा|जी|हांजी|हो|होय|ठीक|चालेल|ओके|હા|હાં|જી|હાજી|ઓકે|બરાબર)(?=$|[\s,.!?।])/i,
 TEAM=/\b(team|agent|human|person|executive|call me|call back|callback|book|booking|enquir|enquiry|inquiry|interested|talk to|speak to|contact me|baat karni|baat karo|call karo|phone karo)\b|टीम|कॉल|फोन|फ़ोन|बुकिंग|बात कर|संपर्क|ટીમ|કૉલ|કોલ|ફોન|બુકિંગ|વાત કર|સંપર્ક/i,
 CANCEL=/^\s*(cancel|stop|no|nope|nahi|nahin|nai|na|skip|later|nako|nahi nako|नहीं|ना|नको|नाही|बाद में|नंतर|ના|નહીં|નથી|પછી)(?=$|[\s,.!?।])/i;
/* spoken numbers -> digits: "nine eight double four", "नौ आठ", "nau aath" */
var NUM={zero:0,oh:0,o:0,shunya:0,sunya:0,one:1,won:1,ek:1,two:2,to:2,too:2,do:2,three:3,tree:3,teen:3,tin:3,four:4,for:4,char:4,chaar:4,five:5,paanch:5,panch:5,six:6,chhe:6,che:6,chheh:6,seven:7,saat:7,sat:7,eight:8,ate:8,aath:8,aat:8,nine:9,nau:9,no:9,
 'शून्य':0,'एक':1,'दो':2,'तीन':3,'चार':4,'पांच':5,'पाँच':5,'छह':6,'छः':6,'सात':7,'आठ':8,'नौ':9,'दोन':2,'पाच':5,'सहा':6,'नऊ':9,
 'શૂન્ય':0,'એક':1,'બે':2,'ત્રણ':3,'ચાર':4,'પાંચ':5,'છ':6,'સાત':7,'આઠ':8,'નવ':9};
function digits(s){s=String(s).replace(/[०-९]/g,function(c){return String(c.charCodeAt(0)-0x966);}).replace(/[૦-૯]/g,function(c){return String(c.charCodeAt(0)-0xAE6);}).toLowerCase();
 var out='',rep=1,w=s.replace(/([0-9])/g,' $1 ').replace(/[^\wऀ-ॿ઀-૿+]+/g,' ').trim().split(/\s+/);
 for(var i=0;i<w.length;i++){var x=w[i];if(x==='double'||x==='dabal'||x==='डबल'||x==='ડબલ'){rep=2;continue;}if(x==='triple'||x==='tripal'||x==='ट्रिपल'){rep=3;continue;}
  var dgt=/^\d$/.test(x)?x:(x in NUM?String(NUM[x]):(/^\d+$/.test(x)?x:''));if(dgt){out+=dgt.length===1?new Array(rep+1).join(dgt):dgt;rep=1;}}
 return out;}


/* ---------- destinations (answer only about the place asked) ---------- */
var DESTS=[{"n": "Kashmir", "a": ["kashmir", "srinagar", "gulmarg", "pahalgam", "sonmarg", "कश्मीर"], "i": true, "p": "5 Nights / 6 Days", "h": ["Houseboat stay and shikara ride", "Gulmarg gondola (Phase 1 & 2)", "Pahalgam valleys and pony rides"], "bt": "March–June for gardens and meadows", "u": "/tours/kashmir-tour-package/"}, {"n": "Kerala", "a": ["kerala", "munnar", "alleppey", "alappuzha", "thekkady", "केरल"], "i": true, "p": "5 Nights / 6 Days", "h": ["Overnight private houseboat", "Munnar tea estates", "Periyar wildlife boat ride"], "bt": "September–March for pleasant weather", "u": "/tours/kerala-tour-package/"}, {"n": "Manali", "a": ["manali", "kullu", "solang", "मनाली"], "i": true, "p": "4 Nights / 5 Days", "h": ["Snow point at Solang / Sissu", "Atal Tunnel drive", "River rafting in Kullu"], "bt": "March–June for summer", "u": "/tours/manali-tour-package/"}, {"n": "Leh Ladakh", "a": ["leh", "ladakh", "pangong", "लद्दाख"], "i": true, "p": "6 Nights / 7 Days", "h": ["Camp at Pangong Lake", "Monasteries of Thiksey and Hemis"], "bt": "May–September when roads to Nubra and Pangong are open", "u": "/tours/leh-ladakh-tour-package/"}, {"n": "Goa", "a": ["goa", "गोवा"], "i": true, "p": "3 Nights / 4 Days", "h": ["Beach resorts for families and couples", "North and South Goa sightseeing", "Mandovi river cruise"], "bt": "November–February for beaches and nightlife", "u": "/tours/goa-tour-package/"}, {"n": "Rajasthan", "a": ["rajasthan", "jaipur", "udaipur", "jodhpur", "jaisalmer", "राजस्थान"], "i": true, "p": "6 Nights / 7 Days", "h": ["Ranakpur Jain temple on the way", "Desert camp with cultural evening", "Heritage hotel stays"], "bt": "October–March", "u": "/tours/rajasthan-tour-package/"}, {"n": "Andaman", "a": ["andaman", "port blair", "havelock", "अंडमान"], "i": true, "p": "5 Nights / 6 Days", "h": ["Snorkelling at Elephant beach", "Radhanagar beach", "Scuba diving on request"], "bt": "October–May", "u": "/tours/andaman-tour-package/"}, {"n": "Char Dham Yatra", "a": ["char dham", "chardham", "kedarnath", "badrinath", "yamunotri", "gangotri", "चार धाम", "केदारनाथ"], "i": true, "p": "9 Nights / 10 Days", "h": ["Helicopter / pony / palki bookings", "Pure vegetarian meals", "Senior-citizen friendly pace"], "bt": "May–June and September–October (temples open late April/May to Diwali)", "u": "/tours/char-dham-yatra-package/"}, {"n": "Dubai", "a": ["dubai", "uae", "abu dhabi", "emirates", "दुबई"], "i": false, "p": "4 Nights / 5 Days", "h": ["Desert safari", "Burj Khalifa", "Theme parks on request"], "bt": "November–March", "u": "/tours/dubai-tour-package/", "v": {"n": "Dubai", "u": "/visa/dubai-uae/", "d": ["Clear colour scan of passport front and back pages (valid at least 6 months)", "Recent passport-size photo with white background", "PAN card copy", "Return flight booking"], "w": "at least 2–3 weeks before travel", "b": "Not required"}}, {"n": "Thailand", "a": ["thailand", "bangkok", "phuket", "pattaya", "krabi", "थाईलैंड"], "i": false, "p": "5 Nights / 6 Days", "h": ["Coral Island speedboat", "Safari World", "Phuket & Krabi add-ons"], "bt": "November–April", "u": "/tours/thailand-tour-package/", "v": {"n": "Thailand", "u": "/visa/thailand/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Thailand Digital Arrival Card (TDAC) – submitted within 3 days before arrival", "Confirmed return or onward ticket within 30 days", "Hotel bookings for the whole stay"], "w": "", "b": ""}}, {"n": "Bali", "a": ["bali", "indonesia", "बाली"], "i": false, "p": "5 Nights / 6 Days", "h": ["Private pool villa options", "Nusa Penida day trip", "Ubud rice terraces"], "bt": "April–October (dry season)", "u": "/tours/bali-tour-package/", "v": {"n": "Indonesia", "u": "/visa/indonesia-bali/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "All Indonesia Arrival Card – within 3 days before arrival", "Bali tourist levy receipt (if visiting Bali)", "Confirmed return ticket"], "w": "at least 2–3 weeks before travel", "b": "Not required"}}, {"n": "Singapore", "a": ["singapore", "सिंगापुर"], "i": false, "p": "4 Nights / 5 Days", "h": ["Universal Studios", "Sentosa island", "Add a cruise or Malaysia"], "bt": "All year (February–April is driest)", "u": "/tours/singapore-tour-package/", "v": {"n": "Singapore", "u": "/visa/singapore/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Recent photo, 35 × 45 mm, white background, matte finish", "Visa application form", "Covering letter"], "w": "at least 3–4 weeks before travel", "b": "Not required"}}, {"n": "Maldives", "a": ["maldives", "maldive", "मालदीव"], "i": false, "p": "4 Nights / 5 Days", "h": ["Beach or water villa", "Meal plans up to all-inclusive", "Seaplane or speedboat transfers"], "bt": "November–April", "u": "/tours/maldives-tour-package/", "v": {"n": "Maldives", "u": "/visa/maldives/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "IMUGA Traveller Declaration – within 96 hours before arrival", "Confirmed return ticket", "Confirmed resort or hotel booking for the whole stay"], "w": "", "b": ""}}, {"n": "Europe", "a": ["europe", "schengen", "switzerland", "swiss", "paris", "france", "italy", "germany", "यूरोप"], "i": false, "p": "7 Nights / 8 Days", "h": ["Swiss Travel Pass", "Jungfraujoch & Mt. Titlis", "Indian / Jain meals arranged"], "bt": "April–October", "u": "/tours/europe-tour-package/", "v": {"n": "Europe", "u": "/visa/schengen/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "2 recent photos, 35 × 45 mm, white background (80% face)", "Covering letter explaining the purpose of travel"], "w": "8–12 weeks before travel (applications open up to 6 months ahead; appointments fill up fast in summer and the Christmas season)", "b": "Required – fingerprints and photo in person at the visa application centre (not repeated if given in the last 59 months)"}}, {"n": "Sri Lanka", "a": ["sri lanka", "srilanka", "colombo", "श्रीलंका"], "i": false, "p": "5 Nights / 6 Days", "h": ["Ramayana trail temples", "Tea country", "Beach stay"], "bt": "December–April for the west and south coast", "u": "/tours/sri-lanka-tour-package/", "v": {"n": "Sri Lanka", "u": "/visa/sri-lanka/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Sri Lanka ETA approval – submitted before travel", "Confirmed return ticket", "Hotel bookings"], "w": "", "b": "Not required"}}, {"n": "Malaysia", "a": ["malaysia", "kuala lumpur", "langkawi", "मलेशिया"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Malaysia", "u": "/visa/malaysia/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Malaysia Digital Arrival Card (MDAC) – submitted within 3 days before arrival", "Confirmed return or onward ticket", "Hotel bookings for the whole stay"], "w": "", "b": ""}}, {"n": "Vietnam", "a": ["vietnam", "hanoi", "ho chi minh", "da nang", "वियतनाम"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Vietnam", "u": "/visa/vietnam/", "d": ["Clear colour scan of passport bio page (valid at least 6 months)", "Recent passport-size photo with white background", "Travel dates and entry/exit airport", "Hotel address in Vietnam"], "w": "at least 3–4 weeks before travel", "b": "Not required"}}, {"n": "United Kingdom", "a": ["uk", "london", "england", "united kingdom", "britain", "लंदन"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "United Kingdom", "u": "/visa/uk/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "Bank statements for the last 6 months (signed and stamped by the bank)", "Income tax returns (ITR) for the last 2–3 years"], "w": "8–12 weeks before travel (you can apply up to 3 months ahead)", "b": "Required – fingerprints and photo in person at the visa application centre"}}, {"n": "United States", "a": ["usa", "america", "united states", "new york", "अमेरिका"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "United States", "u": "/visa/usa/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "Digital photo, 2 × 2 inch (51 × 51 mm), white background", "DS-160 confirmation page"], "w": "as early as possible – interview waiting times can run into months", "b": "Required – fingerprints at the visa application centre, followed by an interview at the US Embassy / Consulate (some renewals may not need an interview)"}}, {"n": "Canada", "a": ["canada", "toronto", "vancouver", "कनाडा"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Canada", "u": "/visa/canada/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "Digital photo as per Canada specifications", "Bank statements for the last 6 months (signed and stamped by the bank)"], "w": "at least 3–4 months before travel", "b": "Required – fingerprints and photo in person (valid for 10 years once given)"}}, {"n": "Australia", "a": ["australia", "sydney", "melbourne", "ऑस्ट्रेलिया"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Australia", "u": "/visa/australia/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "Recent passport-size photo", "Bank statements for the last 6 months (signed and stamped by the bank)"], "w": "at least 8–10 weeks before travel", "b": "Required for applicants in India from 26 October 2026 – fingerprints and photo in person"}}, {"n": "Japan", "a": ["japan", "tokyo", "जापान"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Japan", "u": "/visa/japan/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "Recent photo, 45 × 35 mm, white background", "Visa application form"], "w": "4–6 weeks before travel (applications are accepted up to 3 months ahead)", "b": "Not required"}}, {"n": "Nepal", "a": ["nepal", "kathmandu", "pokhara", "नेपाल"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Nepal", "u": "/visa/", "d": ["Valid Indian passport (6 months validity is safest for air travel) OR original Voter ID card with photo", "Children under 18: passport, or birth certificate / school ID with photo", "Flight or bus tickets and hotel bookings"], "w": "", "b": ""}}, {"n": "Bhutan", "a": ["bhutan", "thimphu", "paro", "भूटान"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Bhutan", "u": "/visa/bhutan/", "d": ["Valid Indian passport (at least 6 months validity) OR original Voter ID card with photo", "Children under 18: passport or birth certificate", "2 recent passport-size photos", "Confirmed hotel bookings for the whole stay (needed for the permit)"], "w": "at least 3–4 weeks before travel", "b": "Not required"}}, {"n": "Mauritius", "a": ["mauritius", "मॉरीशस"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Mauritius", "u": "/visa/mauritius/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Mauritius All-in-One Travel Digital Form – submitted before departure", "Confirmed return ticket", "Hotel bookings for the whole stay"], "w": "", "b": ""}}, {"n": "Seychelles", "a": ["seychelles"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Seychelles", "u": "/visa/seychelles/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Seychelles Travel Authorisation – submitted before departure", "Confirmed return ticket", "Hotel bookings for the whole stay"], "w": "at least 2–3 weeks before travel", "b": "Not required"}}, {"n": "Hong Kong", "a": ["hong kong", "hongkong"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Hong Kong", "u": "/visa/hong-kong/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Hong Kong Pre-arrival Registration (PAR) notification slip – before travel", "Confirmed return or onward ticket", "Hotel bookings"], "w": "", "b": ""}}, {"n": "Philippines", "a": ["philippines", "manila"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Philippines", "u": "/visa/philippines/", "d": ["Passport valid for at least 6 months beyond the stay", "eTravel registration – before arrival", "Confirmed hotel bookings", "Confirmed return or onward ticket"], "w": "", "b": ""}}, {"n": "Qatar", "a": ["qatar", "doha"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Qatar", "u": "/visa/qatar/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Confirmed hotel booking made through Discover Qatar (for the visa waiver)", "Health insurance valid in Qatar", "Confirmed return ticket"], "w": "", "b": ""}}, {"n": "Turkey", "a": ["turkey", "turkiye", "istanbul", "cappadocia", "तुर्की"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Turkey", "u": "/visa/turkey/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Recent photo with white background", "Bank statements for the last 6 months (signed and stamped by the bank)", "Income tax returns (ITR) for the last 2–3 years"], "w": "4–6 weeks before travel", "b": "Depends on the type of visa – we confirm for your case"}}, {"n": "Georgia", "a": ["georgia", "tbilisi"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Georgia", "u": "/visa/georgia/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Recent photo with white background", "Confirmed return flight booking", "Hotel bookings for the whole stay"], "w": "at least 3–4 weeks before travel", "b": "Not required"}}, {"n": "Azerbaijan", "a": ["azerbaijan", "baku"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Azerbaijan", "u": "/visa/azerbaijan/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Clear colour scan of passport bio page", "Confirmed return flight booking", "Hotel bookings"], "w": "at least 2–3 weeks before travel", "b": "Not required"}}, {"n": "Kenya", "a": ["kenya", "masai mara", "nairobi"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Kenya", "u": "/visa/kenya/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Kenya eTA approval", "Recent passport-size photo", "Confirmed return flight booking"], "w": "at least 3–4 weeks before travel", "b": "Not required"}}, {"n": "Oman", "a": ["oman", "muscat"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Oman", "u": "/visa/oman/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Recent photo with white background", "Confirmed return flight booking", "Hotel bookings"], "w": "at least 2–3 weeks before travel", "b": "Not required"}}, {"n": "South Korea", "a": ["south korea", "korea", "seoul"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "South Korea", "u": "/visa/south-korea/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Copies of old passports, if any", "Recent photo, 35 × 45 mm, white background", "Visa application form"], "w": "4–6 weeks before travel", "b": "Not required"}}, {"n": "New Zealand", "a": ["new zealand", "auckland", "queenstown"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "New Zealand", "u": "/visa/new-zealand/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Completed visitor visa application", "2 recent colour photos (taken in the last 6 months)", "Covering letter explaining the purpose of travel"], "w": "at least 6–8 weeks before travel", "b": "May be requested – if Immigration New Zealand asks, fingerprints and photo are given in person at the visa application centre"}}, {"n": "Egypt", "a": ["egypt", "cairo", "मिस्र"], "i": false, "u": "/international-holiday-packages/", "v": {"n": "Egypt", "u": "/visa/egypt/", "d": ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages", "Visa application form", "2 recent passport-size photos with white background", "Covering letter explaining the purpose of travel"], "w": "4–6 weeks before travel", "b": "Usually not required for tourist visas – confirmed for your case when you apply"}}, {"n": "Shimla", "a": ["shimla", "kufri", "शिमला"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Sikkim", "a": ["sikkim", "gangtok", "सिक्किम"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Darjeeling", "a": ["darjeeling", "दार्जिलिंग"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Ooty", "a": ["ooty"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Coorg", "a": ["coorg"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Meghalaya", "a": ["meghalaya", "shillong"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Mussoorie", "a": ["mussoorie"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Nainital", "a": ["nainital"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Rishikesh", "a": ["rishikesh", "haridwar"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Varanasi", "a": ["varanasi", "kashi", "banaras"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Ayodhya", "a": ["ayodhya"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Kutch", "a": ["kutch", "rann of kutch"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Mahabaleshwar", "a": ["mahabaleshwar"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Lonavala", "a": ["lonavala"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Vaishno Devi", "a": ["vaishno devi", "vaishno"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Tirupati", "a": ["tirupati"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Gujarat", "a": ["gujarat", "dwarka", "somnath"], "i": true, "u": "/domestic-holiday-packages/"}, {"n": "Himachal", "a": ["himachal", "dharamshala", "dalhousie"], "i": true, "u": "/domestic-holiday-packages/"}];
var VISA_RX=/\b(visa|visas|vija|viza|document|documents|docs|biometric|biometrics|apply)\b|वीज़ा|वीजा|व्हिसा|डॉक्यूमेंट|डॉक्युमेंट|कागज|कागद|વિઝા|ડોક્યુમેન્ટ|કાગળ/i,
 BEST_RX=/\b(best time|when to go|when should|season|weather|climate|month)\b|मौसम|सही समय|अच्छा समय|कब जाना|हवामान|कधी जा|ऋतू|સમય|ક્યારે જવ|હવામાન|ઋતુ|સીઝન|सीज़न/i;
function findDest(q){var t=norm(q),toks=t.trim().split(' '),best=null,sc=0;
 DESTS.forEach(function(x){x.a.forEach(function(k){var h=hit(t,k,toks);if(h){var s=(k.length+3)*(h===2?1:.7);if(s>sc){sc=s;best=x;}}});});return best;}
function low(s){return s.charAt(0).toLowerCase()+s.slice(1);}
function destAnswer(x,q){var N=T(x.n);
 if(VISA_RX.test(q)){
  if(!x.v)return {a:x.i?T('No visa is needed for {n}, as it is within India. Just carry a valid photo ID such as an Aadhaar card. Would you like a {n} holiday plan?',{n:N}):T('Our team will share the exact document list for {n}. Shall I ask them to call you?',{n:N}),l:[L(T('{n} holidays',{n:N}),x.u)]};
  var v=x.v,VN=T(v.n),a=T('For {n}, keep these documents ready: {d}.',{n:VN,d:v.d.map(function(z){z=T(z);return LG==='en'?low(z):z;}).join('; ')});
  if(v.w)a+=' '+T('Apply {w}.',{w:T(v.w.replace(/\s*\(.*\)$/,''))});
  if(/^required/i.test(v.b))a+=' '+T('Biometrics are required in person.');
  return {a:a,l:[L(T('{n} visa documents',{n:VN}),v.u)]};}
 if(BEST_RX.test(q)&&x.bt)return {a:T('The best time to visit {n} is {bt}.',{n:N,bt:T(x.bt)}),l:[L(T('{n} package',{n:N}),x.u)]};
 if(x.p)return {a:T('Our {n} package is {p}.',{n:N,p:T(x.p.replace(' / ',' and '))})+' '+T('Highlights: {h}.',{h:x.h.map(function(z){return T(z);}).join(', ')})+(x.bt?' '+T('Best time to go: {bt}.',{bt:T(x.bt)}):'')+' '+T('We can customise the dates and hotels for you.'),l:[L(T('{n} package',{n:N}),x.u)]};
 return {a:T('Yes, we plan {n} holidays, customised to your dates, budget and hotel choice.',{n:N}),l:[L(x.i?'Domestic holidays':'International holidays',x.u)]};}

/* ---------- lead capture ---------- */
var lead=null;
function startLead(){lead={s:'name'};bot(T('Sure ji! I will pass your request to our travel team. May I know your good name?'));}
function leadStep(q){var v=q.trim();
 if(CANCEL.test(v)&&(lead.s==='name'||lead.s==='phone')){lead=null;return bot(T('No problem. Ask me anything else, or call us on {p}.',{p:PHONE}));}
 if(lead.s==='name'){lead.name=v.replace(/^(hi|hello|ji|sir)\s+/i,'').replace(/^(my name is|my name|name is|i am|i'm|this is|it's|mera naam|main|mai)\s+/i,'').replace(/\s+(hai|he|here|speaking)$/i,'').replace(/[.,!?]+$/,'').slice(0,60);lead.s='phone';lead.part='';return bot(T('Thank you, {name} ji. Please tell me your 10-digit mobile number.',{name:lead.name.split(' ')[0]}),null,null,[T('Thank you ji. Please tell me your 10-digit mobile number.')]);}
 if(lead.s==='phone'){var plus=/^\s*(\+|plus)/i.test(v),n=(lead.part||'')+digits(v);if(n.length>10&&!plus&&/^91/.test(n)&&n.length===12)n=n.slice(2);if(n.length>10&&!plus&&n.charAt(0)==='0')n=n.slice(1);
  var ok=plus?n.length>=8&&n.length<=15:n.length===10&&/^[6-9]/.test(n);
  if(!ok&&!plus&&n.length>0&&n.length<10){lead.part=n;return bot(T('I got {d}. Please say the remaining {n} digits.',{d:n.split('').join(' '),n:10-n.length}),null,null,[T('I got')].concat(digs(n),[T('Please say the remaining {n} digits.',{n:10-n.length})]));}
  if(!ok){lead.part='';return bot(T('Sorry, that did not sound like a 10-digit mobile number. Please say it again slowly, or type it below.'));}
  lead.part='';lead.phone=n;lead.s='confirm';return bot(T('Your number is {d}. Is that correct?',{d:n.replace(/(\d{5})(\d+)/,'$1 $2')}),null,null,[T('Your number is')].concat(digs(n),[T('Is that correct?')]));}
 if(lead.s==='confirm'){if(CANCEL.test(v)||/wrong|galat|incorrect/i.test(v)){lead.s='phone';return bot(T('No problem, please tell me your mobile number again.'));}
  lead.s='need';return bot(T('Thank you ji. Where would you like to go, or which service do you need?'));}
 if(lead.s==='need'){lead.need=v.slice(0,200);lead.s='pax';return bot(T('How many people are travelling?'));}
 if(lead.s==='pax'){var w={ten:10,das:10,eleven:11,twelve:12,fifteen:15,twenty:20,bees:20},m=v.match(/\d+/),f=v.toLowerCase().trim().split(/\s+/)[0],p=m?parseInt(m[0]):(w[f]||parseInt(digits(f))||0);
  lead.pax=p>0&&p<1000?p:null;return submit();}}
function submit(){var x=lead;lead=null;
 var id=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,function(c){var r=Math.random()*16|0;return (c=='x'?r:(r&3|8)).toString(16);});
 var ref='VA-'+id.slice(0,6).toUpperCase();
 var row={id:id,service:'Voice assistant',destination:x.need,travel_month:null,travellers:x.pax,full_name:x.name,phone:x.phone,email:null,notes:'Enquiry via website voice assistant · page: '+location.pathname};
 var lines=['🎙️ Voice assistant enquiry ('+ref+')','Name: '+x.name,'Mobile: '+x.phone,'Need: '+x.need,x.pax?'Travellers: '+x.pax:''].filter(Boolean);
 fetch(SB+'/rest/v1/service_enquiries',{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify(row)}).catch(function(){});
 try{fetch('https://formsubmit.co/ajax/'+EMAIL,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({_subject:'New voice assistant enquiry '+ref+' – '+x.name,message:lines.join('\n'),_template:'table',_captcha:'false',source:location.href})}).catch(function(){});}catch(_){}
 var a=el('a','vx-ok','💬 '+T('Also send on WhatsApp'));a.href='https://wa.me/'+WA+'?text='+encodeURIComponent(lines.join('\n'));a.target='_blank';a.rel='noopener';
 bot(T('Thank you, {name} ji! Your request is received (reference {ref}). Our team will call you shortly.',{name:x.name.split(' ')[0],ref:ref}),null,a,[T('Thank you ji! Your request is received. Our team will call you shortly.')]);}

/* ---------- main handler ---------- */
var awaitYes=false,misses=0,wantVisa=false;
function handle(q,alts,shown){q=String(q||'').trim();if(!q)return;stopTalk();
 /* pick the best of the recogniser's guesses */
 if(alts&&alts.length>1){if(lead&&lead.s==='phone'){alts.forEach(function(a){if(digits(a).length>digits(q).length)q=a;});}
  else if(!lead){var sc2=function(z){return scoreOf(z).s+(findDest(z)?20:0);},b=sc2(q);alts.forEach(function(a){var s=sc2(a);if(s>b){b=s;q=a;}});}}
 addU(shown||q);inp.value='';
 /* a topic said/typed instead of a name or number: leave the form and answer the topic */
 if(lead&&(lead.s==='name'||(lead.s==='phone'&&!digits(q)))&&(findDest(q)||match(q))&&!/^(my name|name is|i am|i'm|this is|mera naam)/i.test(q)){lead=null;awaitYes=false;}
 if(lead)return leadStep(q);
 if(awaitYes){awaitYes=false;if(YES.test(q))return startLead();if(CANCEL.test(q))return bot(T('Okay ji. Ask me anything else about your travel plans.'));}
 if(/talk to our team/i.test(q)||TEAM.test(q))return startLead();
 var x=findDest(q);
 if(x){misses=0;var r=destAnswer(x,wantVisa&&!VISA_RX.test(q)?q+' visa':q);wantVisa=false;awaitYes=true;return bot(r.a+'\n\n'+T('Would you like our team to call you? Just say yes.'),r.l);}
 var it=match(q);
 if(!it){misses++;if(misses>=2){misses=0;awaitYes=true;return bot(T('Sorry, I could not catch that properly. Shall I ask our travel expert to call you? Just say yes.'));}
  return bot(T('Sorry, I did not catch that. Please say it once more, for example "Dubai holiday", "visa", "passport" or "Jain yatra".'));}
 misses=0;
 if(it.wantC){wantVisa=true;return bot(T(it.a),it.l);}
 if(it.lead){awaitYes=true;return bot(T(it.a),it.l);}
 if(it.id==='ty'||it.id==='hi'||it.id==='dom'||it.id==='intl')return bot(T(it.a),it.l);
 awaitYes=true;bot(T(it.a)+'\n\n'+T('Would you like our team to call you? Just say yes.'),it.l);}

/* ---------- speech in (free browser recognition, Indian English) ---------- */
var SR=window.SpeechRecognition||window.webkitSpeechRecognition,rec=null,listening=false,heard='',heardAlts=[],handsFree=false,quiet=0,gotFinal=false;
function stopListen(){listening=false;mic.classList.remove('on');mic.setAttribute('aria-label','Speak');if(!speaking)live(false);}
function listen(){if(!rec||listening||!opened)return;stopTalk();heard='';heardAlts=[];gotFinal=false;
 try{rec.start();listening=true;mic.classList.add('on');mic.setAttribute('aria-label','Stop listening');live(true,lead&&lead.s==='phone'?T('Listening… say your number slowly'):T('Listening… speak now'));}catch(_){stopListen();}}
if(SR){try{rec=new SR();rec.lang=LANGS.filter(function(x){return x[0]===LG;})[0][2];rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=5;
 rec.onresult=function(e){var t='',fin=false,alts=[];for(var i=0;i<e.results.length;i++){t+=e.results[i][0].transcript;
   if(e.results[i].isFinal){fin=true;for(var a=0;a<e.results[i].length;a++)alts.push(e.results[i][a].transcript);}}
  heard=t;heardAlts=alts;inp.value=t;if(fin)gotFinal=true;};
 rec.onend=function(){var h=heard.trim(),al=heardAlts;heard='';heardAlts=[];stopListen();
  if(h){quiet=0;handle(h,al);}else if(handsFree){quiet++;if(quiet>=2){handsFree=false;quiet=0;sx.textContent=T('Tap the mic when you are ready to speak.');}else setTimeout(listen,250);}};
 rec.onerror=function(e){if(e.error==='aborted')return;
  if(e.error==='not-allowed'||e.error==='service-not-allowed'){handsFree=false;stopListen();sx.textContent=T('Microphone is blocked – please allow it in your browser, or type.');}
  else if(e.error==='no-speech'){sx.textContent=T('I didn\'t hear anything.');}
  else if(e.error==='network'){handsFree=false;stopListen();sx.textContent=T('Voice needs internet – please type, or try again.');}
  else if(e.error==='audio-capture'){handsFree=false;stopListen();sx.textContent=T('No microphone found – please type.');}};
}catch(_){rec=null;}}
/* after a voice reply, keep listening automatically so the customer can just talk */
function afterBot(){if(handsFree&&opened&&!listening)listen();}
mic.onclick=function(){unlock();
 if(!rec){sx.textContent=T('Voice input isn\'t supported in this browser – please type.');inp.focus();return;}
 if(listening){handsFree=false;try{rec.stop();}catch(_){}return;}
 handsFree=true;quiet=0;listen();};
inp.addEventListener('focus',function(){handsFree=false;if(listening&&rec){try{rec.abort();}catch(_){}stopListen();}});

/* ---------- open / close ---------- */
var opened=false,greeted=false,small=function(){return matchMedia('(max-width:700px)').matches;};
function greet(){var h=new Date().getHours(),g=h<12?'Good morning':h<17?'Good afternoon':'Good evening';
 bot(T('Namaste, '+g.toLowerCase()+'!')+' '+T('I am Jaya, your travel assistant at The Real Tours and Travels. Tap the mic and tell me about your travel plans, or choose an option below.'));}
function open(){opened=true;unlock();pan.classList.add('on');fab.classList.add('hide');tip.classList.remove('on');
 if(small()){back.classList.add('on');d.body.classList.add('vx-lock');}
 var jp=d.getElementById('jpop');if(jp&&!jp.hidden){var jx=jp.querySelector('.jpx');if(jx)jx.click();}
 if(!greeted){greeted=true;loadI18n().then(function(){setUI();greet();});}
 else if(!small())setTimeout(function(){inp.focus();},250);}
function close(){opened=false;pan.classList.remove('on');back.classList.remove('on');d.body.classList.remove('vx-lock');fab.classList.remove('hide');
 handsFree=false;stopTalk();if(listening&&rec){try{rec.abort();}catch(_){}}stopListen();}
fab.onclick=open;pan.querySelector('.vx-cl').onclick=close;back.onclick=close;
mu.onclick=function(){muted=!muted;try{localStorage.setItem('rtt_vx_mute',muted?'1':'0');}catch(_){}setMu();if(muted)stopTalk();};
d.addEventListener('keydown',function(e){if(e.key==='Escape'&&opened)close();});
form.addEventListener('submit',function(e){e.preventDefault();handle(inp.value);});
d.querySelectorAll('[data-voice-open]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();open();});});

/* swipe down to close on phones */
(function(){var y0=null;var hd=pan.querySelector('.vx-hd');
 hd.addEventListener('touchstart',function(e){y0=e.touches[0].clientY;},{passive:true});
 hd.addEventListener('touchmove',function(e){if(y0==null)return;var dy=e.touches[0].clientY-y0;if(dy>0)pan.style.transform='translateY('+dy+'px)';},{passive:true});
 hd.addEventListener('touchend',function(e){if(y0==null)return;var dy=e.changedTouches[0].clientY-y0;pan.style.transform='';y0=null;if(dy>90)close();});})();

/* first-visit hint (desktop) */
try{if(!sessionStorage.getItem('rtt_vx_tip')&&!de.classList.contains('is-app')){sessionStorage.setItem('rtt_vx_tip','1');
 setTimeout(function(){if(!opened&&!fab.classList.contains('tuck')){tip.classList.add('on');setTimeout(function(){tip.classList.remove('on');},4500);}},3500);}}catch(_){}
fab.addEventListener('mouseenter',function(){if(!small())tip.classList.add('on');});fab.addEventListener('mouseleave',function(){tip.classList.remove('on');});

/* hide the button while it would cover a link, button or form field */
var q=0;function chk(){q=0;if(opened)return;fab.style.pointerEvents='none';var r=fab.getBoundingClientRect(),h=false;
 [.2,.5,.8].forEach(function(fx){[.2,.5,.8].forEach(function(fy){var e=d.elementFromPoint(r.left+r.width*fx,r.top+r.height*fy);
  if(e&&e!==fab&&!e.closest('.vx-pan,.vx-tip,.float-wa')&&e.closest('a,button,input,select,textarea,label,summary'))h=true;});});
 fab.style.pointerEvents='';fab.classList.toggle('tuck',h);}
addEventListener('scroll',function(){if(!q)q=requestAnimationFrame(chk);},{passive:true});addEventListener('resize',chk);addEventListener('load',chk);setTimeout(chk,600);
})();
