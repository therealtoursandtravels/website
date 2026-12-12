# Voice assistant ("Talk to us") – free, runs fully in the visitor's browser
# (Web Speech API for listening + speaking). build.py writes js/voice.js from this.
from visa import SB_URL, SB_KEY

JS = r"""/* The Real Tours and Travels – voice assistant (browser speech, no paid service) */
(function(){
if(window.__rttVoice)return;window.__rttVoice=1;
var SB='__SB__',KEY='__KEY__';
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

/* ---------- knowledge ---------- */
var L=function(t,h){return {t:t,h:h};};
var KB=[
{id:'hi',k:['hello','hi','hey','hii','namaste','namaskar','good morning','good afternoon','good evening','jai jinendra','नमस्ते','हेलो'],
 a:'Namaste! I can help you with holidays in India and abroad, flights and hotels, passport and visa documents, travel insurance, yatras and group tours. What are you planning?'},
{id:'svc',k:['services','service','what do you do','what do you offer','offer','help me','options','सर्विस'],
 a:'We take care of all your travel needs: domestic and international holidays, flights, hotels and cruises, passport and visa assistance, travel insurance, forex cards, cabs and transfers, yatras including Jain yatras with Maharaj, group tours, honeymoons, customised tours, and FIT and MICE tours.',
 l:[L('Holiday packages','/holiday-packages/'),L('Customise a trip','/customize-your-package/')]},
{id:'dom',k:['domestic','india','kashmir','kerala','goa','manali','shimla','himachal','rajasthan','ladakh','leh','andaman','sikkim','darjeeling','gangtok','meghalaya','uttarakhand','mussoorie','nainital','ooty','coorg','munnar','mountain','mountains','hill station','hills','beach','beaches','north east','gujarat','kutch','कश्मीर','केरल','गोवा'],
 a:'We plan holidays all over India, from mountain escapes like Kashmir, Himachal and Sikkim to Kerala, Goa and Rajasthan, all with family-friendly hotels and private transfers. Tell me your destination, dates and number of travellers and our team will plan it for you.',
 l:[L('Domestic holidays','/domestic-holiday-packages/'),L('Weekend getaways','/weekend-getaways/')]},
{id:'intl',k:['international','abroad','foreign','overseas','dubai','thailand','bangkok','phuket','bali','singapore','malaysia','europe','switzerland','paris','london','uk','maldives','vietnam','japan','australia','new zealand','sri lanka','nepal','bhutan','turkey','egypt','mauritius','usa','america','canada','africa','kenya','विदेश','दुबई'],
 a:'We plan international holidays worldwide: Dubai, Thailand, Bali, Singapore, Europe, the Maldives, Vietnam, Japan and more. Share your destination, travel month and number of travellers and we will create an itinerary for you.',
 l:[L('International holidays','/international-holiday-packages/'),L('Ready packages','/holiday-packages/')]},
{id:'visa',k:['visa','visas','schengen','documents for','document list','biometric','biometrics','वीज़ा','वीजा'],
 a:'For most tourist visas you will need a passport valid for at least 6 months after your return, recent photographs, the last few months of bank statements, income tax returns, a cover letter, and your flight and hotel details. Apply around 4 to 8 weeks before you travel, and many countries also need you to give biometrics in person. Choose your country on our visa page to see its exact document list and upload your documents.',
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
{id:'about',k:['about','who are you','since','history','company','trust','experience'],
 a:'The Real Tours and Travels has been crafting journeys since 1981. Thousands of families have travelled with us for holidays, yatras and visas.',
 l:[L('About us','/about/')]},
{id:'ty',k:['thank you','thanks','thank','ok thanks','bye','goodbye','dhanyavad','shukriya','धन्यवाद','शुक्रिया'],
 a:'Thank you for talking to The Real Tours and Travels. Have a wonderful day, and happy travels!'}
];
var CHIPS=['Our services','Visa documents','International holidays','Jain yatra with Maharaj','Honeymoon','Talk to our team'];

/* ---------- build UI ---------- */
function el(t,c,h){var e=d.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;}
var fab=el('button','vx-fab',I.mic);fab.type='button';fab.setAttribute('aria-label','Talk to us – voice assistant');
var tip=el('div','vx-tip','🎙️ Talk to us');
var back=el('div','vx-back');
var pan=el('div','vx-pan');pan.setAttribute('role','dialog');pan.setAttribute('aria-label','Voice assistant');pan.setAttribute('aria-modal','false');
pan.innerHTML='<div class="vx-hd"><div class="vx-av">'+I.wave+'</div><div class="vx-tt"><b>Travel Assistant</b><small><i></i>The Real Tours and Travels · Online 24/7</small></div>'+
'<button type="button" class="vx-ib vx-mu" aria-label="Turn voice replies off">'+I.snd+'</button><button type="button" class="vx-ib vx-cl" aria-label="Close">'+I.x+'</button></div>'+
'<div class="vx-log" aria-live="polite"></div><div class="vx-ch"></div><div class="vx-st"><span class="vx-eq"><i></i><i></i><i></i><i></i></span><span class="vx-sx"></span></div>'+
'<form class="vx-ft" autocomplete="off"><input class="vx-in" type="text" placeholder="Type or tap the mic…" aria-label="Your message" maxlength="300" enterkeyhint="send">'+
'<button type="submit" class="vx-sd" aria-label="Send">'+I.send+'</button><button type="button" class="vx-mc" aria-label="Speak">'+I.mic+'</button></form>';
d.body.appendChild(back);d.body.appendChild(pan);d.body.appendChild(tip);d.body.appendChild(fab);
var log=pan.querySelector('.vx-log'),chips=pan.querySelector('.vx-ch'),stat=pan.querySelector('.vx-st'),sx=pan.querySelector('.vx-sx'),
 form=pan.querySelector('form'),inp=pan.querySelector('.vx-in'),mic=pan.querySelector('.vx-mc'),mu=pan.querySelector('.vx-mu');
CHIPS.forEach(function(c){var b=el('button',null);b.type='button';b.textContent=c;b.onclick=function(){handle(c);};chips.appendChild(b);});

/* ---------- speech out (free browser voices) ---------- */
var TTS='speechSynthesis' in window,muted=false,voice=null;
try{muted=localStorage.getItem('rtt_vx_mute')==='1';}catch(_){}
function setMu(){mu.innerHTML=muted?I.mute:I.snd;mu.setAttribute('aria-label',muted?'Turn voice replies on':'Turn voice replies off');}
setMu();
function pickVoice(){if(!TTS)return;var v=speechSynthesis.getVoices();if(!v.length)return;
 var pref=[/en-IN/i,/en-GB/i,/en-US/i,/^en/i];var good=/natural|neural|online|neerja|veena|heera|google|samantha|serena|sonia|libby/i,fem=/female|neerja|veena|heera|samantha|serena|sonia|libby|zira|aria|jenny|kalpana|swara/i;
 for(var i=0;i<pref.length&&!voice;i++){var c=v.filter(function(x){return pref[i].test(x.lang);});if(!c.length)continue;
  voice=c.find(function(x){return good.test(x.name)&&fem.test(x.name);})||c.find(function(x){return good.test(x.name);})||c.find(function(x){return fem.test(x.name);})||c[0];}}
if(TTS){pickVoice();speechSynthesis.onvoiceschanged=pickVoice;}
var speaking=false;
function live(on,txt){stat.classList.toggle('live',on);sx.textContent=txt||'';}
function stopTalk(){if(TTS){speechSynthesis.cancel();}speaking=false;if(!listening)live(false);}
function say(text){if(!TTS||muted)return;stopTalk();pickVoice();
 var clean=text.replace(/@/g,' at ').replace(/www\./g,'').replace(/98431 21212/g,'9 8 4 3 1, 2 1 2 1 2').replace(/[•–]/g,', ');
 var parts=clean.match(/[^.!?]+[.!?]*/g)||[clean];speaking=true;live(true,'Speaking…');
 parts.forEach(function(p,i){var u=new SpeechSynthesisUtterance(p.trim());if(voice){u.voice=voice;u.lang=voice.lang;}else u.lang='en-IN';u.rate=1;u.pitch=1.02;
  if(i===parts.length-1)u.onend=u.onerror=function(){speaking=false;if(!listening)live(false);};speechSynthesis.speak(u);});}

/* ---------- messages ---------- */
function scroll(){log.scrollTop=log.scrollHeight;}
function addU(t){var m=el('div','vx-m vx-u');m.textContent=t;log.appendChild(m);scroll();}
function addB(t,links,extra){var m=el('div','vx-m vx-b');m.appendChild(d.createTextNode(t));
 if(links&&links.length){var w=el('div','vx-ln');links.forEach(function(x){var a=el('a');a.href=x.h;a.textContent=x.t+' →';w.appendChild(a);});m.appendChild(w);}
 if(extra)m.appendChild(extra);log.appendChild(m);scroll();}
function bot(t,links,extra){var ty=el('div','vx-ty','<i></i><i></i><i></i>');log.appendChild(ty);scroll();
 setTimeout(function(){ty.remove();addB(t,links,extra);say(t);},420);}

/* ---------- understanding ---------- */
function norm(s){return (' '+String(s).toLowerCase().replace(/[^\wऀ-ॿ\s-]/g,' ').replace(/\s+/g,' ')+' ');}
function hit(t,k){if(/[ऀ-ॿ]/.test(k))return t.indexOf(k)>-1;return t.indexOf(' '+k+' ')>-1||(k.length>4&&t.indexOf(' '+k)>-1);}
function match(q){var t=norm(q),best=null,sc=0;
 KB.forEach(function(it){var s=0;it.k.forEach(function(k){if(hit(t,k))s+=k.length+3;});if(s>sc){sc=s;best=it;}});return best;}
var YES=/^\s*(yes|yeah|yep|ya|haan|han|ha|sure|ok|okay|please|हाँ|हां|जी)\b/i,
 TEAM=/\b(team|agent|human|person|executive|call me|call back|callback|book|booking|enquir|enquiry|inquiry|interested|talk to|speak to|contact me)\b/i,
 CANCEL=/^\s*(cancel|stop|no|nahi|nahin|skip|later|नहीं)\b/i;

/* ---------- lead capture ---------- */
var lead=null;
function startLead(){lead={s:'name'};bot('Sure! I will pass your request to our travel team. May I know your name?');}
function leadStep(q){var v=q.trim();
 if(CANCEL.test(v)&&lead.s!=='need'){lead=null;return bot('No problem. Ask me anything else, or call us on '+PHONE+'.');}
 if(lead.s==='name'){lead.name=v.replace(/^(my name is|i am|this is|main|mera naam)\s+/i,'').slice(0,60);lead.s='phone';return bot('Thank you, '+lead.name.split(' ')[0]+'. What is your mobile number?');}
 if(lead.s==='phone'){var dg=v.replace(/[^0-9+]/g,''),n=dg.replace(/\D/g,'');var ok=dg.charAt(0)==='+'?n.length>=8&&n.length<=15:n.length>=10&&n.length<=13;
  if(!ok)return bot('Please share a valid 10-digit mobile number. Outside India, start with your country code.');lead.phone=n;lead.s='need';return bot('Got it. Where would you like to go, or which service do you need?');}
 if(lead.s==='need'){lead.need=v.slice(0,200);lead.s='pax';return bot('How many people are travelling?');}
 if(lead.s==='pax'){var w={one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,ek:1,do:2,teen:3,char:4,paanch:5},m=v.match(/\d+/),p=m?parseInt(m[0]):(w[v.toLowerCase().split(' ')[0]]||0);
  lead.pax=p>0&&p<1000?p:null;return submit();}}
function submit(){var x=lead;lead=null;
 var id=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,function(c){var r=Math.random()*16|0;return (c=='x'?r:(r&3|8)).toString(16);});
 var ref='VA-'+id.slice(0,6).toUpperCase();
 var row={id:id,service:'Voice assistant',destination:x.need,travel_month:null,travellers:x.pax,full_name:x.name,phone:x.phone,email:null,notes:'Enquiry via website voice assistant · page: '+location.pathname};
 var lines=['🎙️ Voice assistant enquiry ('+ref+')','Name: '+x.name,'Mobile: '+x.phone,'Need: '+x.need,x.pax?'Travellers: '+x.pax:''].filter(Boolean);
 fetch(SB+'/rest/v1/service_enquiries',{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify(row)}).catch(function(){});
 try{fetch('https://formsubmit.co/ajax/'+EMAIL,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({_subject:'New voice assistant enquiry '+ref+' – '+x.name,message:lines.join('\n'),_template:'table',_captcha:'false',source:location.href})}).catch(function(){});}catch(_){}
 var a=el('a','vx-ok','💬 Also send on WhatsApp');a.href='https://wa.me/'+WA+'?text='+encodeURIComponent(lines.join('\n'));a.target='_blank';a.rel='noopener';
 bot('Thank you, '+x.name.split(' ')[0]+'! Your request is received (reference '+ref+'). Our team will call you shortly.',null,a);}

/* ---------- main handler ---------- */
var awaitYes=false;
function handle(q){q=String(q||'').trim();if(!q)return;stopTalk();addU(q);inp.value='';
 if(lead)return leadStep(q);
 if(awaitYes){awaitYes=false;if(YES.test(q))return startLead();}
 if(/talk to our team/i.test(q)||TEAM.test(q))return startLead();
 var it=match(q);
 if(!it)return bot('Sorry, I did not quite get that. You can ask me about holidays, flights and hotels, visas, passports, insurance or yatras. Or say "talk to team" and we will call you back.');
 if(it.lead){awaitYes=true;return bot(it.a,it.l);}
 if(it.id==='ty'||it.id==='hi')return bot(it.a,it.l);
 awaitYes=true;bot(it.a+'\n\nWould you like our team to call you? Just say yes.',it.l);}

/* ---------- speech in (free browser recognition) ---------- */
var SR=window.SpeechRecognition||window.webkitSpeechRecognition,rec=null,listening=false,heard='';
function stopListen(){listening=false;mic.classList.remove('on');mic.setAttribute('aria-label','Speak');if(!speaking)live(false);}
if(SR){try{rec=new SR();rec.lang='en-IN';rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=1;
 rec.onresult=function(e){var t='',fin=false;for(var i=e.resultIndex;i<e.results.length;i++){t+=e.results[i][0].transcript;if(e.results[i].isFinal)fin=true;}
  heard=t;inp.value=t;if(fin){heard='';stopListen();handle(t);}};
 rec.onend=function(){var h=heard;heard='';stopListen();if(h)handle(h);};
 rec.onerror=function(e){stopListen();if(e.error==='not-allowed'||e.error==='service-not-allowed'){sx.textContent='Microphone blocked – please allow it, or type your question.';}
  else if(e.error==='no-speech'){sx.textContent='I didn\'t hear anything. Tap the mic and try again.';}else{sx.textContent='Please type your question.';}};
}catch(_){rec=null;}}
mic.onclick=function(){
 if(!rec){sx.textContent='Voice input isn\'t supported in this browser – please type.';inp.focus();return;}
 if(listening){try{rec.stop();}catch(_){}return;}
 stopTalk();try{rec.start();listening=true;mic.classList.add('on');mic.setAttribute('aria-label','Stop listening');live(true,'Listening…');}catch(_){stopListen();}};

/* ---------- open / close ---------- */
var opened=false,greeted=false,small=function(){return matchMedia('(max-width:700px)').matches;};
function open(){opened=true;pan.classList.add('on');fab.classList.add('hide');tip.classList.remove('on');
 if(small()){back.classList.add('on');d.body.classList.add('vx-lock');}
 var jp=d.getElementById('jpop');if(jp&&!jp.hidden){var jx=jp.querySelector('.jpx');if(jx)jx.click();}
 if(!greeted){greeted=true;var h=new Date().getHours(),g=h<12?'Good morning':h<17?'Good afternoon':'Good evening';
  bot(g+'! Welcome to The Real Tours and Travels. Tap the mic and tell me about your travel plans, or choose an option below.');}
 else if(!small())setTimeout(function(){inp.focus();},250);}
function close(){opened=false;pan.classList.remove('on');back.classList.remove('on');d.body.classList.remove('vx-lock');fab.classList.remove('hide');
 stopTalk();if(listening&&rec){try{rec.abort();}catch(_){}}stopListen();}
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
"""

def write(root):
    import os
    js = JS.replace("__SB__", SB_URL).replace("__KEY__", SB_KEY)
    os.makedirs(os.path.join(root, "js"), exist_ok=True)
    with open(os.path.join(root, "js", "voice.js"), "w") as f:
        f.write(js)
