(function(){
const F=document.querySelector('#flight-search form[data-kind=flight]');if(!F)return;
const SB='__SB__',KEY='__KEY__';
const AL={AI:'Air India',IX:'Air India Express','6E':'IndiGo',SG:'SpiceJet',QP:'Akasa Air',UK:'Vistara',I5:'AIX Connect','9I':'Alliance Air',S5:'Star Air',EK:'Emirates',EY:'Etihad Airways',QR:'Qatar Airways',FZ:'flydubai',G9:'Air Arabia',WY:'Oman Air',GF:'Gulf Air',KU:'Kuwait Airways',SV:'Saudia',XY:'flynas',J9:'Jazeera Airways',SQ:'Singapore Airlines',TR:'Scoot',TG:'Thai Airways',FD:'Thai AirAsia',AK:'AirAsia',D7:'AirAsia X',MH:'Malaysia Airlines',OD:'Batik Air',VN:'Vietnam Airlines',VJ:'VietJet Air',GA:'Garuda Indonesia',CX:'Cathay Pacific',UL:'SriLankan Airlines',KB:'Druk Air',RA:'Nepal Airlines',BG:'Biman',MU:'China Eastern',CA:'Air China',CZ:'China Southern',JL:'Japan Airlines',NH:'ANA',KE:'Korean Air',OZ:'Asiana',QF:'Qantas',VA:'Virgin Australia',NZ:'Air New Zealand',BA:'British Airways',VS:'Virgin Atlantic',LH:'Lufthansa',LX:'SWISS',OS:'Austrian',AF:'Air France',KL:'KLM',AZ:'ITA Airways',IB:'Iberia',TK:'Turkish Airlines',PC:'Pegasus',SU:'Aeroflot',AA:'American Airlines',UA:'United Airlines',DL:'Delta',AC:'Air Canada',ET:'Ethiopian Airlines',KQ:'Kenya Airways',MS:'EgyptAir',SA:'South African Airways',MK:'Air Mauritius',HY:'Uzbekistan Airways',KC:'Air Astana',J2:'Azerbaijan Airlines',LO:'LOT',SK:'SAS',AY:'Finnair',EI:'Aer Lingus',TP:'TAP Portugal'};
const an=c=>AL[c]||c;
const box=F.querySelector('.fres'),btn=F.querySelector('.fshow'),bar=btn.closest('.fsr');
if(bar.hidden){fetch(SB+'/functions/v1/flight-search',{headers:{apikey:KEY,Authorization:'Bearer '+KEY}}).then(r=>r.ok?r.json():{}).then(j=>{if(j.ready)bar.hidden=false;}).catch(()=>{});}
let legs=[],sel=[],src='';
const BAGS=['No extra baggage','+5 kg per person','+10 kg per person','+15 kg per person','+20 kg per person','+25 kg per person','+30 kg per person','1 extra bag (23 kg) per person'];
const code=v=>{v=(v||'').trim();const m=v.match(/\(([A-Za-z]{3})\)\s*$/);if(m)return m[1].toUpperCase();if(/^[A-Za-z]{3}$/.test(v))return v.toUpperCase();const o=[...document.querySelectorAll('#fapts option')].find(o=>o.textContent.toLowerCase()===v.toLowerCase()||o.value.toLowerCase().startsWith(v.toLowerCase()+' ('));return o?(o.value.match(/\(([A-Z]{3})\)/)||[])[1]:'';};
const tm=s=>s.slice(11,16);
const hr=s=>+s.slice(11,13);
const dd=s=>{const d=new Date(s.slice(0,10)+'T00:00');return d.toLocaleDateString('en-IN',{day:'numeric',month:'short'});};
const plus=(a,b)=>{const n=Math.round((new Date(b.slice(0,10))-new Date(a.slice(0,10)))/864e5);return n>0?'<sup>+'+n+'</sup>':'';};
const esc=t=>String(t==null?'':t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pl=(n,w,p)=>n+' '+(n==1?w:p);
const CAB={'Economy':'ECONOMY','Premium Economy':'PREMIUM_ECONOMY','Business':'BUSINESS','First':'FIRST'};
const nm=f=>AL[f.airline]||f.airline_name||f.airline;
const inr=n=>'₹'+Math.round(n).toLocaleString('en-IN');
const fareTxt=o=>o&&o.fare&&o.fare.total?(o.fare.currency==='INR'?inr(o.fare.total):o.fare.currency+' '+Math.round(o.fare.total).toLocaleString('en-IN')):'';
const hasFares=()=>legs.some(l=>l.some(o=>o.fare&&o.fare.total));
const bagTxt=b=>b.baggage||(src==='timetable'?'Baggage allowance confirmed in your quote':'Check-in baggage: we will confirm');
function boundHtml(b,label){const f0=b.flights[0],fl=b.flights[b.flights.length-1];const names=[...new Set(b.flights.map(nm))];
 return '<div class="fob">'+(label?'<span class="fobl">'+label+'</span>':'')+'<div class="foa"><b>'+esc(names.join(' + '))+'</b><small>'+esc(b.flights.map(x=>x.number).join(', '))+'</small></div>'+
 '<div class="fot"><b>'+tm(f0.departs)+'</b><small>'+esc(f0.from)+(f0.from_terminal?' · T'+esc(f0.from_terminal):'')+'</small></div><div class="fod"><small>'+esc(b.total||'&nbsp;')+'</small><i></i><small>'+(b.stops?b.stops+' stop'+(b.stops>1?'s':'')+' · '+esc(b.via.join(', ')):'Non-stop')+'</small></div><div class="fot"><b>'+tm(fl.arrives)+plus(f0.departs,fl.arrives)+'</b><small>'+esc(fl.to)+(fl.to_terminal?' · T'+esc(fl.to_terminal):'')+'</small></div>'+
 '<div class="fobag">🧳 '+esc(bagTxt(b))+'<br><span>👜 Cabin bag as per airline</span></div></div>';}
function summary(o,label){return o.bounds.map((b,i)=>{const f0=b.flights[0],fl=b.flights[b.flights.length-1];return (label||(o.bounds.length>1?(i?'Return':'Onward'):''))+(label||o.bounds.length>1?': ':'')+[...new Set(b.flights.map(nm))].join(' + ')+' '+b.flights.map(x=>x.number).join(', ')+' · '+f0.from+' '+dd(f0.departs)+' '+tm(f0.departs)+' → '+fl.to+' '+tm(fl.arrives)+(dd(fl.arrives)!==dd(f0.departs)?' ('+dd(fl.arrives)+')':'')+' · '+(b.stops?b.stops+' stop'+(b.stops>1?'s':'')+' via '+b.via.join(', '):'non-stop')+(b.total?' · '+b.total:'')+(b.baggage?' · Included: '+b.baggage:'')+(i===0&&fareTxt(o)?' · Fare seen online: '+fareTxt(o)+' (approx.)':'');});}
const FL=[['early','🌅','Early morning','Before 6 am',h=>h<6],['morning','☀️','Morning','6 am – 12 pm',h=>h>=6&&h<12],['afternoon','🌤️','Afternoon','12 pm – 6 pm',h=>h>=12&&h<18],['night','🌙','Evening & night','After 6 pm',h=>h>=18]];
const SORTS=[['dep','Earliest departure'],['late','Latest departure'],['dur','Shortest duration'],['arr','Earliest arrival']];
let st=[];// per leg: {t:Set, a:Set, sort, n}
const dep0=o=>o.bounds[0].flights[0].departs,arrL=o=>{const b=o.bounds[0];return b.flights[b.flights.length-1].arrives;};
const mins=o=>o.bounds.reduce((s,b)=>s+(b.total_min||0),0);
const pass=(o,s)=>{const h=hr(dep0(o));if(s.t.size&&!FL.some(f=>s.t.has(f[0])&&f[4](h)))return false;if(s.a.size&&!s.a.has(o.bounds[0].flights[0].airline))return false;return true;};
const srt=(a,b,k)=>k==='price'?((a.fare&&a.fare.total||1e12)-(b.fare&&b.fare.total||1e12))||dep0(a).localeCompare(dep0(b)):k==='late'?dep0(b).localeCompare(dep0(a)):k==='dur'?(mins(a)-mins(b))||dep0(a).localeCompare(dep0(b)):k==='arr'?arrL(a).localeCompare(arrL(b)):dep0(a).localeCompare(dep0(b));
function legLabel(i){return legs.length>1?(i?'Return flight':'Onward flight'):'';}
const DAYS=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],MONS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const longd=s=>{const d=new Date(s.slice(0,10)+'T00:00');return DAYS[d.getDay()]+', '+d.getDate()+' '+MONS[d.getMonth()];};
function logo(c,name){return '<span class="flogo"><em>'+esc(c)+'</em><img src="https://pics.avs.io/96/96/'+encodeURIComponent(c)+'.png" alt="'+esc(name||c)+' logo" loading="lazy" onerror="this.remove()"></span>';}
function card(o,i,k){const b=o.bounds[0],f0=b.flights[0],fl=b.flights[b.flights.length-1],name=[...new Set(b.flights.map(nm))].join(' + '),on=sel[i]===k;
 const leg=x=>{const a=x.flights[0],z=x.flights[x.flights.length-1];return '<div class="fotimes"><div class="fot"><b>'+tm(a.departs)+'</b><small>'+esc(a.from)+(a.from_terminal?' · T'+esc(a.from_terminal):'')+'</small></div><div class="fod"><small>'+esc(x.total||'')+'</small><span class="fline"><i></i><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z" transform="rotate(90 12 12)"/></svg></span><small class="'+(x.stops?'fstop':'fns')+'">'+(x.stops?x.stops+' stop'+(x.stops>1?'s':'')+' · '+esc(x.via.join(', ')):'Non-stop')+'</small></div><div class="fot r"><b>'+tm(z.arrives)+plus(a.departs,z.arrives)+'</b><small>'+esc(z.to)+(z.to_terminal?' · T'+esc(z.to_terminal):'')+'</small></div></div>';};
 return '<label class="fo'+(on?' on':'')+'"><input type="radio" name="fpick'+i+'" value="'+k+'"'+(on?' checked':'')+'>'+
  '<div class="foal">'+logo(f0.airline,name)+'<div><b>'+esc(name)+'</b><small>'+esc(b.flights.map(x=>x.number).join(' · '))+(f0.aircraft?' · '+esc(f0.aircraft):'')+'</small></div></div>'+
  '<div class="fomid">'+o.bounds.map((x,j)=>(o.bounds.length>1?'<span class="fobl">'+(j?'Return':'Onward')+'</span>':'')+leg(x)).join('')+'</div>'+
  '<div class="foact">'+(fareTxt(o)?'<span class="fopr" style="display:block;margin-bottom:6px;line-height:1.15"><b style="display:block;font:700 20px Jost,sans-serif;color:var(--ink)">'+fareTxt(o)+'</b><small style="font-size:11.5px;color:var(--muted)">approx. · '+(F.adults.value*1+F.children.value*1+F.infants.value*1>1?'all travellers':'per person')+'</small></span>':'')+'<span class="fopk">'+(on?'✓ Selected':'Select')+'</span></div>'+
  (b.baggage?'<div class="fofoot"><span>🧳 Included: '+esc(b.baggage)+'</span><span>👜 Cabin bag as per airline</span></div>':'<div class="fofoot fofs"></div>')+'</label>';}
function draw(){
 const allSel=legs.every((_,i)=>sel[i]!=null),pax=+F.adults.value+ +F.children.value+ +F.infants.value;
 const fr=code(F.from.value),to=code(F.to.value);
 let h='<div class="frtop"><div class="frroute"><span><b>'+esc(fr)+'</b><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M4 12h15m-5-5 5 5-5 5"/></svg><b>'+esc(to)+'</b>'+(legs.length>1?'<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M4 12h15m-5-5 5 5-5 5"/></svg><b>'+esc(fr)+'</b>':'')+'</span><small>'+longd(F.depart.value)+(legs.length>1&&F.ret.value?' – '+longd(F.ret.value):'')+' · '+pl(pax,'Traveller','Travellers')+' · '+esc(F.cabin.value)+'</small></div><button type="button" class="frmod">✎ Modify search</button></div>'+
 '<div class="frinfo"><span>ℹ️</span><p>'+(hasFares()?'<b>Fares shown are approximate</b> public airline fares, checked just now. Select your flight'+(legs.length>1?'s':'')+' – we confirm the final fare before you pay.':'<b>Pick your flight'+(legs.length>1?'s':'')+'</b> and we will send you the best fare on WhatsApp / email.')+(src==='timetable'?' Showing direct flights – need a connecting flight? Mention it in Notes. Baggage allowance is confirmed with your quote.':'')+'</p></div>';
 h+=legs.map((opts,i)=>{const s=st[i];const list=opts.filter(o=>pass(o,s)).sort((a,b)=>srt(a,b,s.sort));const shown=list.slice(0,s.n);
  const acount={};opts.forEach(o=>{const c=o.bounds[0].flights[0].airline;acount[c]=(acount[c]||0)+1;});
  const anames={};opts.forEach(o=>{const f=o.bounds[0].flights[0];anames[f.airline]=nm(f);});
  return '<div class="frleg" data-l="'+i+'">'+(legLabel(i)?'<div class="frlh"><span class="frstep">'+(i+1)+'</span><b>'+legLabel(i)+'</b><small>'+esc(i?to+' → '+fr:fr+' → '+to)+' · '+longd(i?F.ret.value:F.depart.value)+'</small>'+(sel[i]!=null?'<em>✓ Selected</em>':'')+'</div>':'')+
  (opts.length?'<div class="frbar"><div class="frtime">'+FL.map(f=>{const c=opts.filter(o=>f[4](hr(dep0(o)))).length;return '<button type="button" data-t="'+f[0]+'" class="'+(s.t.has(f[0])?'on':'')+'"'+(c?'':' disabled')+'><span>'+f[1]+'</span><b>'+f[2]+'</b><small>'+f[3]+'</small></button>';}).join('')+'</div>'+
   '<div class="fral"><span class="fralh">Airlines</span>'+Object.keys(acount).sort((a,b)=>acount[b]-acount[a]).map(c=>'<button type="button" data-a="'+esc(c)+'" class="'+(s.a.has(c)?'on':'')+'">'+logo(c,anames[c])+esc(anames[c])+' <small>'+acount[c]+'</small></button>').join('')+'</div>'+
   '<div class="frsort"><span><b>'+list.length+'</b> flight'+(list.length!==1?'s':'')+(list.length!==opts.length?' of '+opts.length:'')+'</span><label>Sort by <select data-s>'+SORTS.map(([k,t])=>'<option value="'+k+'"'+(s.sort===k?' selected':'')+'>'+t+'</option>').join('')+'</select></label>'+(s.t.size||s.a.size?'<button type="button" class="frclr">Clear filters</button>':'')+'</div></div>'+
   '<div class="frl">'+(shown.length?shown.map(o=>card(o,i,opts.indexOf(o))).join(''):'<p class="frempty">No flights match these filters. <button type="button" class="frclr">Clear filters</button></p>')+'</div>'+
   (list.length>shown.length?'<button type="button" class="frmore">Show '+Math.min(10,list.length-shown.length)+' more flights <small>('+(list.length-shown.length)+' left)</small></button>':'')
  :'<p class="frempty">No direct flights found for this date. Press <b>Get Flight Quote</b> – we will check connecting flights for you.</p>')+'</div>';}).join('');
 if(sel.some(x=>x!=null))h+='<div class="fsel"><div class="fselh"><span class="frstep">✓</span><div><b>Your selected flight'+(legs.length>1?'s':'')+'</b><small>Add baggage and preferences, then send your quote request</small></div></div>'+
  legs.map((o,i)=>sel[i]!=null?'<div class="fselc">'+summary(o[sel[i]],legLabel(i)).map(esc).join('<br>')+'</div>':'').join('')+
  (allSel?'':'<p class="frwarn">Please also select your '+(sel[0]==null?'onward':'return')+' flight above.</p>')+
  '<div class="fselg"><label>🧳 Extra check-in baggage<select class="fxbag">'+BAGS.map(b=>'<option>'+b+'</option>').join('')+'</select></label><label>💺 Seat preference<select class="fxseat"><option>No preference</option><option>Window</option><option>Aisle</option><option>Seats together (family)</option><option>Extra legroom</option></select></label><label>🍽️ Meal<select class="fxmeal"><option>As per airline</option><option>Jain meal</option><option>Vegetarian meal</option><option>Non-vegetarian meal</option><option>Child meal</option><option>Diabetic meal</option></select></label></div>'+
  '<button type="button" class="btn gold frgo">Book this flight – continue ↓</button></div>';
 box.innerHTML=h;
 box.querySelector('.frmod').onclick=()=>{const y=F.getBoundingClientRect().top+scrollY-(document.querySelector('header.site')?.offsetHeight||0)-12;scrollTo({top:y,behavior:'smooth'});};
 box.querySelectorAll('.frleg').forEach(L=>{const i=+L.dataset.l,s=st[i];
  L.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{s.t.has(b.dataset.t)?s.t.delete(b.dataset.t):s.t.add(b.dataset.t);s.n=10;keep(draw);});
  L.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{s.a.has(b.dataset.a)?s.a.delete(b.dataset.a):s.a.add(b.dataset.a);s.n=10;keep(draw);});
  const so=L.querySelector('[data-s]');if(so)so.onchange=()=>{s.sort=so.value;keep(draw);};
  L.querySelectorAll('.frclr').forEach(b=>b.onclick=()=>{s.t.clear();s.a.clear();s.n=10;keep(draw);});
  const mo=L.querySelector('.frmore');if(mo)mo.onclick=()=>{s.n+=10;keep(draw);};
  L.querySelectorAll('input[type=radio]').forEach(r=>r.onchange=()=>{const pick=()=>{sel[i]=+r.value;keep(draw);
   const next=legs.findIndex((_,j)=>sel[j]==null);const tgt=next>=0?box.querySelector('.frleg[data-l="'+next+'"]'):box.querySelector('.fsel');if(tgt)tgt.scrollIntoView({behavior:'smooth',block:'start'});};const o=legs[i][+r.value];if(o.group_fare&&!o.gf_ok&&window.rttGroupFare){r.checked=false;rttGroupFare(()=>{o.gf_ok=true;pick();});return;}pick();});});
 const go=box.querySelector('.frgo');if(go)go.onclick=()=>{const sh=F.querySelector('.fcontact');if(sh)sh.hidden=false;const c=F.querySelector('.fgrid2:not(.fselg)')||F.contact;c.scrollIntoView({behavior:'smooth',block:'center'});setTimeout(()=>{(F.name.value?F.contact:F.name).focus({preventScroll:true});},450);};
}
function keep(fn){const g=c=>{const x=box.querySelector(c);return x?x.value:null;};const v=[g('.fxbag'),g('.fxseat'),g('.fxmeal')];fn();[['.fxbag',v[0]],['.fxseat',v[1]],['.fxmeal',v[2]]].forEach(([c,x])=>{const e=box.querySelector(c);if(e&&x)e.value=x;});}
window.RTT_FSEL=()=>{if(!legs.length||!sel.some(x=>x!=null))return null;const g=c=>{const x=box.querySelector(c);return x?x.value:'';};const out=[];legs.forEach((o,i)=>{if(sel[i]!=null){out.push(...summary(o[sel[i]],legLabel(i)));if(o[sel[i]].group_fare)out.push('Group fare: customer accepted the rules');}});const xb=g('.fxbag'),st=g('.fxseat'),ml=g('.fxmeal');if(xb&&xb!==BAGS[0])out.push('Extra baggage: '+xb);if(st&&st!=='No preference')out.push('Seat: '+st);if(ml&&ml!=='As per airline')out.push('Meal: '+ml);return out;};
function reset(){if(legs.length){legs=[];sel=[];st=[];box.hidden=true;box.innerHTML='';}}
['from','to','depart','ret','adults','children','infants','cabin'].forEach(n=>F[n]&&F[n].addEventListener('change',reset));
F.querySelectorAll('input[name=ftrip]').forEach(r=>r.addEventListener('change',reset));
btn.addEventListener('click',async()=>{
 const t=F.querySelector('input[name=ftrip]:checked').value,msg=F.querySelector('.fmsg');msg.className='fmsg vmsg';msg.textContent='';
 const show=e=>{box.hidden=false;box.innerHTML='<div class="frinfo"><span>ℹ️</span><p>'+e+'</p></div>';};
 if(t==='Multi-city')return show('For multi-city trips, fill in all your flights and press <b>Get Flight Quote</b> – we will send the best routing and fare.');
 const fr=code(F.from.value),to=code(F.to.value);
 if(!fr||!to)return show('Please choose the From and To cities from the list (e.g. Mumbai (BOM)) to see flights.');
 if(fr===to)return show('From and To cannot be the same.');
 if(!F.depart.value)return show('Please choose your departure date.');
 if(t==='Round trip'&&!F.ret.value)return show('Please choose your return date.');
 if(t==='Round trip'&&F.ret.value<F.depart.value)return show('Return date must be after the departure date.');
 if(+F.infants.value>+F.adults.value)return show('Each infant must travel with an adult.');
 btn.disabled=true;box.hidden=false;box.innerHTML='<div class="frload"><div class="frlt"><span class="frspin"></span><b>Finding flights '+esc(fr)+' → '+esc(to)+'</b><small>Checking all airlines – this takes a few seconds</small></div>'+'<div class="fsk"><i></i><i></i><i></i></div>'.repeat(3)+'</div>';box.scrollIntoView({behavior:'smooth',block:'start'});
 try{const r=await fetch(SB+'/functions/v1/flight-search',{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+KEY,'Content-Type':'application/json'},body:JSON.stringify({from:fr,to,depart:F.depart.value,ret:t==='Round trip'?F.ret.value:'',adults:+F.adults.value,children:+F.children.value,infants:+F.infants.value,cabin:CAB[F.cabin.value]||'ECONOMY',nonstop:!!F.querySelector('input[name=fpref][value="Non-stop flights only"]:checked')})});
  const j=await r.json().catch(()=>({}));
  if(!r.ok)throw j.error||r.status;
  src=j.source||'';legs=(j.legs||[]).map(l=>l.map(o=>Object.assign({},o,{fare:null})));/* airline prices hidden on the website */sel=legs.map(()=>null);st=legs.map(()=>({t:new Set(),a:new Set(),sort:hasFares()?'price':'dep',n:10}));
  if(!legs.length||legs.every(l=>!l.length))show('We could not load flights for this date online. Just press <b>Get Flight Quote</b> – our team will check all airlines and send you the options.');else draw();
 }catch(e){show('Live flight list is not available right now. Just press <b>Get Flight Quote</b> – our team will check all airlines and send you the options.');}
 btn.disabled=false;
});
})();
