"""New-visitor counter. Each phone or computer is counted once, on its first visit; a returning visitor is never counted again.
The mark 'rttSeen' stays in the visitor's browser. Supabase gets only the time, the source site, the first page and phone/computer: no name, no IP, no ID.
The total is shown only in the office page (/admin/). Database: migration site_new_visitors."""
from visa import SB_URL, SB_KEY

JS = """<script>(function(){const K='rttSeen';try{if(localStorage.getItem(K)||navigator.webdriver||/bot|crawl|spider|slurp|lighthouse|headless|preview/i.test(navigator.userAgent)||!/(^|\\.)therealtoursandtravels\\.com$/.test(location.hostname))return;}catch(e){return;}
const u=new URLSearchParams(location.search);let s=u.get('utm_source')||'';if(!s&&document.referrer)try{s=new URL(document.referrer).hostname.replace(/^www\\./,'');}catch(e){}
if(!s&&matchMedia('(display-mode: standalone)').matches)s='app';const pg=location.pathname,ph=/Mobi|Android|iPhone/i.test(navigator.userAgent);
let t;function go(){if(document.hidden||t)return;t=setTimeout(async()=>{t=0;if(document.hidden||localStorage.getItem(K))return;try{localStorage.setItem(K,'1');const r=await fetch('"""+SB_URL+"""/rest/v1/rpc/visitor_new',{method:'POST',keepalive:true,headers:{apikey:'"""+SB_KEY+"""','Content-Type':'application/json'},body:JSON.stringify({p_source:s,p_page:pg,p_phone:ph})});if(!r.ok)localStorage.removeItem(K);}catch(e){try{localStorage.removeItem(K);}catch(x){}}},2500);}
document.addEventListener('visibilitychange',go);go();})();</script>"""

ADMIN_BOX = '<div id="vsBox" class="card" style="display:none;margin-bottom:14px"><b>👀 New visitors on the website</b><div class="stats" id="vsN" style="margin-top:10px"></div><p class="msg" id="vsS" style="margin:10px 0 0"></p></div>\n'
ADMIN_JS = """<script>(function(){try{localStorage.setItem('rttSeen','office');}catch(e){} /* office devices are not counted */
async function load(){const c=await window.rttAdminClient(),{data:d,error}=await c.rpc('visitor_report');if(error||!d)return;const N=document.getElementById('vsN'),S=document.getElementById('vsS');N.textContent='';
for(const [k,t] of [['today','Today'],['yesterday','Yesterday'],['week','Last 7 days'],['month','This month'],['total','Total']]){const x=document.createElement('div'),b=document.createElement('b'),l=document.createElement('span');x.className='stat';b.textContent=Number(d[k]).toLocaleString('en-IN');l.textContent=t;x.append(b,l);N.append(x);}
S.textContent=(d.sources.length?'Where they came from (30 days): '+d.sources.map(x=>x[0]+' '+x[1]).join(' · ')+'. ':'')+'Each phone or computer is counted only once.';document.getElementById('vsBox').style.display='block';}
const w=setInterval(()=>{if(document.getElementById('vApp').hidden)return;clearInterval(w);load();setInterval(load,60000);},800);})();</script>"""
