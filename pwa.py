"""Installable app (PWA): manifest, service worker, install button and offline page."""
import json

VERSION = "rtt-v22"

def manifest(NAME):
    return json.dumps({
        "name": NAME,
        "short_name": "Real Tours",
        "description": "Holidays, flights, hotels, cruises, visas and passports – The Real Tours and Travels. Serving travellers across India since 1981.",
        "id": "/",
        "start_url": "/?source=app",
        "scope": "/",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#ffffff",
        "theme_color": "#D7191F",
        "lang": "en-IN",
        "categories": ["travel", "lifestyle"],
        "icons": [
            {"src": "/img/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/img/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        "shortcuts": [
            {"name": "Flights, Hotels & Cruise", "short_name": "Book travel", "url": "/flights-hotels/?source=app", "icons": [{"src": "/img/icon-192.png", "sizes": "192x192"}]},
            {"name": "Customized Packages", "short_name": "Plan a trip", "url": "/customize-your-package/?source=app", "icons": [{"src": "/img/icon-192.png", "sizes": "192x192"}]},
            {"name": "Visa services", "short_name": "Visa", "url": "/visa/?source=app", "icons": [{"src": "/img/icon-192.png", "sizes": "192x192"}]},
            {"name": "Travel insurance quote", "short_name": "Insurance", "url": "/insurance/?source=app", "icons": [{"src": "/img/icon-192.png", "sizes": "192x192"}]},
            {"name": "Passport services", "short_name": "Passport", "url": "/passport/?source=app", "icons": [{"src": "/img/icon-192.png", "sizes": "192x192"}]},
        ],
    }, ensure_ascii=False, indent=1)

def service_worker(urls, cssv):
    pre = ["/", "/offline/", "/style.css?v=" + cssv, "/img/logo.png", "/img/icon-192.png", "/favicon.png"] + [u for u in urls if u != "/"]
    return f"""// The Real Tours and Travels – app service worker
const CACHE='{VERSION}';
const PRECACHE={json.dumps(pre)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(CACHE).then(c=>Promise.allSettled(PRECACHE.map(u=>c.add(u)))).then(()=>self.skipWaiting()));}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()));}});
self.addEventListener('push',e=>{{let d={{}};try{{d=e.data.json()}}catch(_){{}}e.waitUntil(self.registration.showNotification(d.title||'New enquiry',{{body:d.body||'',icon:'/img/icon-192.png',badge:'/img/icon-192.png',tag:'office-'+Date.now(),requireInteraction:!!d.urgent,vibrate:d.urgent?[300,120,300,120,300]:[200],data:{{url:d.url||'/admin/'}}}}));}});
self.addEventListener('notificationclick',e=>{{e.notification.close();const u=new URL(e.notification.data&&e.notification.data.url||'/admin/',location.origin);if(u.origin!==location.origin)return;e.waitUntil(clients.openWindow(u.href));}});
self.addEventListener('fetch',e=>{{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin)return; // never touch Supabase, Razorpay, WhatsApp or form submissions
  if(r.mode==='navigate'||u.pathname.startsWith('/js/')){{ // pages and scripts: network first (always the latest version), fall back to cache, then offline page
    e.respondWith(fetch(r,{{cache:'no-cache'}}).then(res=>{{const c=res.clone();caches.open(CACHE).then(x=>x.put(r,c));return res;}})
      .catch(()=>caches.match(r,{{ignoreSearch:true}}).then(m=>m||caches.match('/offline/'))));return;
  }}
  e.respondWith(caches.match(r).then(m=>{{const net=fetch(r).then(res=>{{if(res.ok){{const c=res.clone();caches.open(CACHE).then(x=>x.put(r,c));}}return res;}}).catch(()=>m);return m||net;}}));
}});
"""

def offline_body(PHONE, PHONE_RAW, WA):
    return f"""<section style="padding:70px 0"><div class="wrap" style="max-width:640px;text-align:center">
<img src="/img/logo.png" alt="The Real Tours and Travels logo" width="110" height="110" style="margin:0 auto 18px">
<h1 style="font-size:32px;color:var(--wine)">You're offline</h1>
<p class="lead">Please check your internet connection and try again. You can still call or WhatsApp us.</p>
<div class="btns" style="justify-content:center;margin-top:20px"><a class="btn gold" href="tel:{PHONE_RAW}">📞 Call {PHONE}</a><a class="btn ghost" href="{WA}">💬 WhatsApp</a><a class="btn outline" href="/">Try again</a></div>
</div></section>"""

HEAD = """<script>if(matchMedia('(display-mode: standalone)').matches||navigator.standalone)document.documentElement.classList.add('is-app');</script>
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="Real Tours">"""

# Install button + iPhone instructions + service-worker registration
BODY = """<nav class="appbar" aria-label="App">
<a href="/"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d='M3 11 12 4l9 7'/><path d='M5 10v10h5v-6h4v6h5V10'/></svg>Home</a><a href="/flights-hotels/#flights"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d='M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z'/></svg>Book</a><a class="ab-plan" href="/customize-your-package/"><b><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d='M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z'/><path d='M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z'/></svg></b>Plan Trip</a><a href="https://wa.me/919843121212" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d='M21 11.5a8.5 8.5 0 0 1-12.6 7.4L3 20.5l1.6-5.2A8.5 8.5 0 1 1 21 11.5z'/><path d='M8.5 9.5c.3 2.6 2.4 4.7 5 5l1.2-1.3 2 .9-.4 1.6c-3.8.4-8.6-4.3-8.2-8.2l1.6-.4.9 2z'/></svg>Chat</a><a href="/account/"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx='12' cy='8' r='4'/><path d='M4 21c.8-4 4-6 8-6s7.2 2 8 6'/></svg>Account</a></nav>
<button type="button" class="app-install" id="appInstall" hidden>📲 Install app</button>
<div class="ios-tip" id="iosTip" hidden role="dialog" aria-label="Install on iPhone"><button type="button" class="ios-x" aria-label="Close">✕</button>
<b>Install The Real Tours and Travels app</b><ol class="ios-steps" id="iosSteps"><li>Tap <b>•••</b> at the bottom-right of Safari, then tap <span class="ios-share">⬆︎</span> <b>Share</b>. (Older iPhones: tap the <span class="ios-share">⬆︎</span> Share button in the bottom bar.)</li><li>Scroll down and tap <b>Add to Home Screen</b>.</li><li>Keep <b>Open as Web App</b> switched on if you see it, then tap <b>Add</b>.</li></ol><p class="ios-inapp" id="iosInapp" hidden>You are inside the Instagram / Facebook / WhatsApp browser. Tap <b>•••</b> and choose <b>Open in Safari</b> (or Open in browser) first, then follow the steps.</p></div>
<div class="ios-arrow" id="iosArrow" hidden aria-hidden="true">⬇</div>
<script>
(function(){
 if('serviceWorker' in navigator)window.addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}));
 const btn=document.getElementById('appInstall'),tip=document.getElementById('iosTip');
 const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
 if(standalone){document.documentElement.classList.add('is-app');
  if(location.pathname!=='/'){const r=document.querySelector('header.site .hrow');if(r){const k=document.createElement('button');k.type='button';k.className='app-back';k.setAttribute('aria-label','Back');k.textContent='‹';k.onclick=()=>{if(history.length>1&&document.referrer.indexOf(location.host)>-1)history.back();else location.href='/';};r.prepend(k);}}
  // Phones keep the home-screen app paused in memory. When it is opened again, load the latest website version by itself
  // (never while a form is being filled, a payment is open, or on the login / agent / admin pages).
  let away=0,dirty=false,v0=0;['input','change'].forEach(n=>addEventListener(n,()=>{dirty=true;},true));
  const ver=async()=>{try{const r=await fetch(location.pathname,{method:'HEAD',cache:'no-store'});return r.ok&&Date.parse(r.headers.get('last-modified')||'')||0;}catch(_){return 0;}};
  addEventListener('load',async()=>{v0=await ver();});
  document.addEventListener('visibilitychange',async()=>{if(document.hidden){away=Date.now();return;}
   if('serviceWorker' in navigator)navigator.serviceWorker.getRegistration().then(r=>r&&r.update()).catch(()=>{});
   if(!away||Date.now()-away<6e4||dirty||window.Razorpay||['account','agent','admin'].includes(location.pathname.split('/')[1]))return;
   const v=await ver();if(v>v0&&!dirty)location.reload();});
  const here=location.pathname;document.querySelectorAll('.appbar a').forEach(a=>{const h=new URL(a.href,location).pathname;if(h===here||(h!=='/'&&here.startsWith(h)))a.classList.add('on');});return;}
 let dismissed=false;try{dismissed=localStorage.getItem('rtt_app_x')==='1';}catch(_){}
 let ev=null;
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;btn.hidden=false;});
 btn.addEventListener('click',async e=>{e.stopPropagation();if(ev){ev.prompt();await ev.userChoice;ev=null;btn.hidden=true;}else{tip.hidden=!tip.hidden;btn.classList.toggle('open',!tip.hidden);const ar=document.getElementById('iosArrow');if(ar&&ios&&!inapp)ar.hidden=tip.hidden;}});
 document.addEventListener('click',e=>{if(!tip.hidden&&!tip.contains(e.target)&&e.target!==btn){tip.hidden=true;btn.classList.remove('open');const ar=document.getElementById('iosArrow');if(ar)ar.hidden=true;}});
 const ua=navigator.userAgent;
 const ios=/iphone|ipad|ipod/i.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
 const inapp=/FBAN|FBAV|Instagram|Line\\/|WhatsApp|Snapchat/i.test(ua);
 const iv=+((ua.match(/Version\/(\d+)/)||[])[1]||0);if(ios&&iv&&iv<26)document.getElementById('iosArrow').classList.add('mid');
 if(ios){btn.hidden=false;document.getElementById('iosInapp').hidden=!inapp;
  if(/crios|edgios|fxios/i.test(ua))document.getElementById('iosSteps').firstElementChild.innerHTML='Tap the <span class="ios-share">⬆︎</span> <b>Share</b> button at the top-right, next to the address bar.';}
 tip.querySelector('.ios-x').addEventListener('click',()=>{tip.hidden=true;document.getElementById('iosArrow').hidden=true;btn.hidden=true;try{localStorage.setItem('rtt_app_x',String(Date.now()));}catch(_){}});
 // a dismissed button comes back after 7 days
 try{const t=+localStorage.getItem('rtt_app_x');dismissed=t>1&&Date.now()-t<7*864e5;}catch(_){}
 if(dismissed&&ios)btn.hidden=true;
 addEventListener('appinstalled',()=>{btn.hidden=true;});
})();
</script>"""

CSS = """
.app-install{position:fixed;left:16px;bottom:18px;z-index:60;border:0;background:#fff;color:var(--crimson);font:600 15px 'Jost',sans-serif;padding:12px 18px;border-radius:999px;box-shadow:0 8px 22px rgba(0,0,0,.18);border:1.5px solid var(--red);cursor:pointer}
.app-install[hidden],.ios-tip[hidden]{display:none!important}.app-install.open{background:var(--red);color:#fff}
.ios-tip{position:fixed;left:12px;right:12px;bottom:84px;z-index:70;background:#fff;border:1px solid var(--line);border-top:5px solid var(--red);border-radius:16px;padding:16px 18px;box-shadow:0 16px 40px rgba(0,0,0,.2)}
.ios-tip p{margin:6px 0 0;color:var(--muted)}.ios-steps{margin:8px 0 0;padding-left:20px;color:var(--ink);font-size:14.5px}.ios-steps li{margin:4px 0}.ios-inapp{background:#fdf0f0;border-radius:10px;padding:8px 10px;color:var(--crimson)!important;font-size:13.5px}.ios-share{display:inline-block;border:1px solid var(--line);border-radius:6px;padding:0 6px;color:#0a84ff}
.ios-x{position:absolute;right:10px;top:8px;border:0;background:none;font-size:18px;color:var(--muted);cursor:pointer}
html.is-app .topbar,html.is-app .float-wa,html.is-app .app-install,html.is-app .hcta{display:none!important}
.appbar{display:none}
html.is-app .appbar{display:grid;grid-template-columns:repeat(5,1fr);align-items:end;position:fixed;left:0;right:0;bottom:0;z-index:80;background:#fff;border-top:1px solid var(--line);box-shadow:0 -6px 18px rgba(0,0,0,.06);padding:6px 4px calc(6px + env(safe-area-inset-bottom))}
.appbar a{display:flex;flex-direction:column;align-items:center;gap:2px;text-decoration:none;color:var(--muted);font-size:11.5px;font-weight:600}.appbar a span{font-size:20px;line-height:1}.appbar a.on{color:var(--red)}.appbar a svg{width:23px;height:23px}.appbar a{gap:3px;font-size:11px}.ab-plan b{display:contents}.appbar a.on{color:#8f1d24}.appbar a.on svg{background:#f8ecec;border-radius:999px;padding:3px 14px;box-sizing:content-box}
html.is-app body{padding-bottom:calc(64px + env(safe-area-inset-bottom))}
html.is-app .hero .seal{display:none}html.is-app .hero .wrap{padding-top:22px!important;padding-bottom:30px!important}html.is-app .fsec{margin-top:0}
@media(max-width:700px){.float-wa{bottom:16px;right:12px;width:50px;height:50px;font-size:22px}main .btns{padding-right:0}}

.ios-arrow{position:fixed;right:22px;bottom:6px;z-index:75;font-size:40px;color:var(--red);text-shadow:0 2px 8px rgba(0,0,0,.25);animation:iosb 1s ease-in-out infinite}.ios-arrow.mid{right:auto;left:50%;margin-left:-16px}.ios-arrow[hidden]{display:none!important}@keyframes iosb{0%,100%{transform:translateY(0)}50%{transform:translateY(10px)}}
/* iPhone fixes */
@supports(-webkit-touch-callout:none){input,select,textarea{font-size:16px!important}}
html.is-app header.site{padding-top:env(safe-area-inset-top)}
html.is-app header.site .wrap,html.is-app main,html.is-app footer{padding-left:max(18px,env(safe-area-inset-left));padding-right:max(18px,env(safe-area-inset-right))}
/* App only: plain text is not selectable, so a tap does not open Chrome's Touch to Search. Remove these 2 lines to undo. */
html.is-app body{-webkit-user-select:none;user-select:none}
html.is-app :is(input,textarea,a[href^="tel:"],a[href^="mailto:"],.ref,.eref,.agp,.af-pnr,.af-pnr~p,.af-dup,.paidok,.msg,.ag-msg,#ag_em,#ag_bk,#ag_tx){-webkit-user-select:text;user-select:text}
html.is-app{-webkit-tap-highlight-color:transparent}html.is-app body{overscroll-behavior-y:none;-webkit-text-size-adjust:100%}
html.is-app .appbar{padding-left:env(safe-area-inset-left);padding-right:env(safe-area-inset-right)}
.app-back{display:none}html.is-app .app-back{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;margin-right:6px;border:1px solid var(--line);border-radius:50%;background:#fff;color:var(--red);font-size:28px;line-height:1;padding:0 0 3px;cursor:pointer;flex:none}
@media print{.app-install,.ios-tip{display:none!important}}
"""
