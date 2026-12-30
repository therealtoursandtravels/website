"""Seasonal content – THE file to edit in every weekly refresh (then log it in weekly_refresh.json and run build.py).
HERO    = the one photo, headline and button on top of the home page (kept to one of each: owner, 30 Dec 2026)
DEALS   = offer cards on the home page      STRIP = "Where to go" cards      SPECIAL = our speciality tours (home page)
OFFERS  = slideshow on /offers/             (the app home slideshow is SLIDES in apphome.py)
ONE CARD PER OFFER on the home page: a place or offer may appear in only one of DEALS, STRIP and SPECIAL. The build stops if a link repeats.
Rules: no prices, no new discounts, only coupons that are active in Supabase and never print the code itself (customers log in to see it); photos must be from the place named.
`until` (YYYY-MM-DD) is the last day of an offer. It hides by itself at midnight India time and the next build leaves it out for good. Every seasonal offer must have one."""
import datetime
import expert

TODAY = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=330)).strftime("%Y-%m-%d")


def live(rows, pos=-1):
    """Leaves out everything whose last day is over."""
    return [x for x in rows if not x[pos] or x[pos] >= TODAY]


# photo in img/, photo description, headline (the button is always the WhatsApp expert button)
HERO = ("h-kashmir", "Gulmarg gondola over the snow, Kashmir", "Safe, stress-free trips, planned personally for your family")

OFFERS = [
 ("Republic Day weekend", "A members' coupon for 23–26 January trips", "Book by 20 January. Log in or register to get your code.", "Get my code", "#ofList", "h-udaipur", "City Palace on Lake Pichola, Udaipur", "2027-01-20"),
 ("Winter holidays", "A members' coupon on holiday packages", "Book by 10 January. Log in or register to get your code.", "Get my code", "#ofList", "h-kashmir", "Gulmarg gondola over the snow, Kashmir", "2027-01-10"),
 ("Travel together", "Refer a friend and you both get 100 points", "Points are added after your friend's first booking.", "Get my referral code", "account/", "h-andaman", "Beach on Havelock Island, Andaman", ""),
]

# (when, place, line, link, photo, photo description)
STRIP = [
 ("January – February", "Gulmarg, Kashmir", "The snow months. Ride the gondola and stay on a houseboat.", "tours/kashmir-tour-package/", "c-kashmir", "Snow in Kashmir"),
 ("January – March", "Andaman", "Havelock's beaches and short ferry rides that suit the whole family.", "tours/andaman-tour-package/", "h-andaman", "Beach on Havelock Island, Andaman"),
 ("January – March", "Kerala", "Houseboats, tea hills and dry, sunny days before the summer heat.", "tours/kerala-tour-package/", "g-kerala", "Houseboat on the Kerala backwaters"),
 ("February – April", "Vietnam", "Ha Long Bay, Hoi An and Da Nang, with vegetarian and Jain meals arranged.", "international-holiday-packages/", "c-vietnam", "Ha Long Bay, Vietnam"),
]

# Our speciality tours: (headline, line, link text, link, photo)
SPECIAL = [
 ("Jain Yatra with our own Maharaj", "Palitana, Shikharji, Girnar and more, with pure Jain food cooked fresh every day.", "See Jain yatras", "jain-yatra-tours-with-maharaj/", "h-jain"),
 ("Senior citizen tours", "A comfortable pace, fewer hotel changes and wheelchair help at airports.", "See senior tours", "senior-citizen-tours/", "c-senior"),
 ("Trips made for your family", "Your own places, dates, hotels and meals, with time for children and grandparents.", "Plan our trip", "customize-your-package/", "h-friends"),
 ("Europe and multi-country trips", "Several countries in one plan, with visas, trains and vegetarian meals looked after.", "See the Europe plan", "tours/europe-tour-package/", "h-swiss"),
]
STRIP_TITLE = "Where to go from January to May"

# Offer cards right under the search box on the home page. Only real offers that are running now (coupons must be active in Supabase).
# (small label, headline, line, link text, link, until)
DEALS = [
 ("Till 31 December", "Win a Goa getaway", "Book an international holiday and enter our lucky draw.", "See the offer", "offers/#goa-offer", "2026-12-31"),
 ("Best price", "Seen a lower price elsewhere?", "Show us the quote. We will try to beat it.", "Send my quote", "beat-my-quote/", ""),
 ("Till 10 January", "₹500 off winter holidays", "On holiday packages of ₹40,000 or more.", "Log in for the code", "offers/#ofList", "2027-01-10"),
 ("Till 20 January", "₹300 off Republic Day trips", "Travel 23–26 January, bookings of ₹15,000 or more.", "Log in for the code", "offers/#ofList", "2027-01-20"),
 ("New members", "₹100 in welcome points", "Yours when you create a free account.", "Join free", "account/#signup", ""),
 ("Refer a friend", "₹100 in points for both of you", "Added after your friend's first booking.", "Get my referral code", "account/", ""),
]

from html import escape as E

def _until(u):
    return f' data-until="{u}"' if u else ""


def hero(root="", rating="4.8", wa="", tel="", phone=""):
    """One photo, one headline (the page's h1), one line of trust points and one button. The search box follows straight after it."""
    ph, alt, head = HERO
    trust = (f'<ul class="htl" aria-label="Why travellers trust us"><li>Since 1981</li><li>{rating} ★ on Google</li><li>24×7 support</li>'
             f'<li><a href="{root}jain-yatra-tours-with-maharaj/">Jain food tours with our own Maharaj</a></li></ul>')
    return (f'<section class="hero home-hero hone"><img class="hone-bg" src="{root}img/{ph}.webp" srcset="{root}img/{ph}-m.webp 900w, {root}img/{ph}.webp 1600w" sizes="100vw" alt="{E(alt)}" width="1600" height="1000" fetchpriority="high">'
            f'<div class="wrap homecpt"><div><h1>{head}</h1>{trust}<div class="hcall"><a class="btn gold" href="{wa}" target="_blank" rel="noopener">{expert.ASK}</a><a href="tel:{tel}">or call {phone}</a></div></div></div></section>')


def special(root=""):
    c = "".join(f'<a class="fcard" href="{root}{l}" style="--fi:url({root}img/{p}.jpg)"><h3>{E(h)}</h3><p>{E(d)}</p><em>{E(a)} ›</em></a>' for h, d, a, l, p in SPECIAL)
    links = [x[4].split("#")[0] for x in live(DEALS) if not x[4].startswith(("offers/", "account/"))] + [x[3] for x in STRIP] + [x[3] for x in SPECIAL]
    assert len(links) == len(set(links)), "season.py: the same offer or place is on the home page twice"
    return f'<section class="spc"><div class="wrap"><h2>What we do best</h2><p class="spl">Trips that need a person to plan them.</p><div class="feat2">{c}</div></div></section>'


def strip(root=""):
    c = "".join(f'<a class="szc" href="{root}{l}"><img src="{root}img/{p}.jpg" alt="{E(a)}" loading="lazy" width="640" height="420"><span><small>{E(w)}</small><b>{E(n)}</b><em>{E(d)}</em></span></a>' for w, n, d, l, p, a in STRIP)
    return f'<section class="szn"><div class="wrap"><h2>{E(STRIP_TITLE)}</h2><div class="szg">{c}</div></div></section>'


def deals(root=""):
    """Offers beside the search box. Expired cards remove themselves; the row keeps the first four that are left."""
    c = "".join(f'<a class="dlc{" dl1" if i == 0 else ""}" href="{root}{l}"{_until(u)}><small>{E(k)}</small><b>{E(h)}</b><span>{E(t)}</span><i>{E(a)} ›</i></a>' for i, (k, h, t, a, l, u) in enumerate(live(DEALS)))
    return (f'<div class="dls" aria-label="Offers running now"><div class="dlh"><h2>Current offers</h2><a href="{root}offers/">All offers ›</a></div><div class="dlg">{c}</div></div>'
            "<script>(function(){var d=new Date(Date.now()+330*6e4).toISOString().slice(0,10),g=document.querySelector('.dlg');g.querySelectorAll('[data-until]').forEach(function(x){if(x.dataset.until<d)x.remove();});[].slice.call(g.children,4).forEach(function(x){x.remove();});})();</script>")


def offers(root):
    sl = "".join(f'<div class="rs{" on" if i == 0 else ""}"{_until(t[7])}><img src="{root}img/{t[5]}.jpg" alt="{E(t[6])}"{"" if i == 0 else " loading=lazy"} width="1600" height="1000"><div><span class="rs-tag">{E(t[0])}</span><h2>{E(t[1])}</h2><span class="rs-line">{E(t[2])}</span><a class="btn gold" href="{t[4] if t[4].startswith("#") else root + t[4]}">{E(t[3])}</a></div></div>' for i, t in enumerate(live(OFFERS)))
    return f'<div class="rs-box" data-rs><div class="rs-stage" aria-label="Current offers">{sl}</div><div class="rs-dots"></div></div>{JS}'


JS = """<script>document.querySelectorAll('[data-rs]').forEach(function(H){
var td=new Date(Date.now()+330*6e4).toISOString().slice(0,10);H.querySelectorAll('[data-until]').forEach(function(x){if(x.dataset.until<td)x.remove();});
var S=[].slice.call(H.querySelectorAll('.rs')),B=[].slice.call(H.querySelectorAll('.rs-bg img')),D=H.querySelector('.rs-dots'),c=0,hold=false,x0=null;
if(!S.length){if(H.classList.contains('rs-box'))H.remove();return;}
function ph(e){if(e&&e.dataset.src){e.src=innerWidth<=900?e.dataset.src.replace('.webp','-m.webp'):e.dataset.src;e.removeAttribute('data-src');}}
function go(i){c=(i+S.length)%S.length;ph(B[c]);if(B.length>1&&!B[(c+1)%B.length].src)setTimeout(function(){ph(B[(c+1)%B.length]);},2500);[S,B,[].slice.call(D.children)].forEach(function(L){L.forEach(function(e,k){e.classList.toggle('on',k===c);});});S.forEach(function(e,k){e.inert=k!==c;});}
S.forEach(function(_,k){var b=document.createElement('button');b.type='button';b.setAttribute('aria-label','Show banner '+(k+1)+' of '+S.length);b.onclick=function(){hold=true;go(k);};D.appendChild(b);});
go(0);if(S.length<2){D.remove();return;}
var G=H.querySelector('.rs-stage');
['mouseenter','focusin'].forEach(function(n){G.addEventListener(n,function(){hold=true;});});['mouseleave','focusout'].forEach(function(n){G.addEventListener(n,function(){hold=false;});});
G.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});G.addEventListener('touchend',function(e){var d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>45){go(c+(d<0?1:-1));}},{passive:true});
if(!matchMedia('(prefers-reduced-motion:reduce)').matches)setInterval(function(){if(!hold&&!document.hidden)go(c+1);},6500);
});</script>"""

CSS = """
.hero.home-hero.hone{padding:0!important;min-height:0!important;overflow:hidden}.hone-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%}
.hone.home-hero:has(.homecpt):before{display:none!important}.hero.home-hero.hone:has(.homecpt):after{display:block!important;content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(255,255,255,.95) 0%,rgba(255,255,255,.84) 45%,rgba(255,255,255,.1) 80%)!important}
.hone .homecpt{padding-top:44px!important;padding-bottom:112px!important}.hone .homecpt h1{font-size:clamp(27px,3.1vw,42px)!important;line-height:1.16;max-width:680px;margin:0 0 18px!important;color:var(--wine);text-wrap:balance}
.hone .homecpt .btn{background:#9b3a3f;border-color:#9b3a3f;box-shadow:none;padding:12px 24px;font-size:16px}
.htl{list-style:none;display:flex;flex-wrap:wrap;gap:6px 0;margin:0 0 20px;padding:0;font-size:16px;font-weight:500;color:#3d3638}.htl li{display:flex;align-items:center;white-space:nowrap}.htl li+li:before{content:"";width:4px;height:4px;border-radius:50%;background:currentColor;opacity:.55;margin:0 12px}.htl a{color:inherit;text-decoration:none}.htl a:hover{text-decoration:underline}
.spc{padding:48px 0 56px!important}.spc h2{font-size:clamp(24px,2.6vw,32px);margin:0;text-align:left}.spc .feat2{grid-template-columns:repeat(4,1fr);gap:24px;margin-top:22px}
.spl{color:#4a4546;font-size:17px;margin:8px 0 0}
.svcmore{margin-top:22px}.svcmore>summary{list-style:none;cursor:pointer;margin:0 auto;width:max-content;max-width:100%;border:1.5px solid #9b3a3f;color:#9b3a3f;border-radius:999px;padding:12px 26px;font-weight:600}.svcmore>summary::-webkit-details-marker{display:none}.svcmore[open]>summary{margin-bottom:22px}
@media(max-width:1000px){.spc .feat2{grid-template-columns:1fr 1fr}}
@media(max-width:900px){.hero.home-hero.hone:has(.homecpt):after{background:linear-gradient(180deg,rgba(40,32,34,.46),rgba(40,32,34,.76))!important}.hone .homecpt{padding-top:22px!important;padding-bottom:62px!important}.hone .homecpt h1{color:#fff;font-size:25px!important;margin-bottom:14px!important}.hone .homecpt .btn{padding:10px 20px;font-size:15px}
.htl{color:#fff;font-size:14.5px;gap:3px 0;margin-bottom:15px}.htl li+li:before{margin:0 9px}.htl li:last-child{flex-basis:100%}.htl li:last-child:before{display:none}
.home-hero.hone:has(.homecpt)+.fsec{margin-top:-40px}}
@media(max-width:560px){.spc .feat2{grid-template-columns:1fr}.spc .fcard{min-height:200px!important}}
.rs-bg{position:absolute;inset:0}.rs-bg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1s}.rs-bg img.on{opacity:1}.rs-bg img[src*=andaman]{object-position:50% 88%}
.rs-stage{display:grid}.rs{grid-area:1/1;opacity:0;visibility:hidden;transition:opacity .6s}.rs.on{opacity:1;visibility:visible}
.homecpt h1.rs-h1{font-family:inherit;font-size:15px!important;font-weight:500;line-height:1.5;color:#4a4546;margin:0 0 14px!important}
.homecpt .rs h2{font-size:clamp(27px,3.3vw,42px);line-height:1.14;margin:6px 0 10px;max-width:660px;color:var(--wine);text-wrap:balance;text-align:left}
.rs-tag{display:block;color:#9b3a3f;font-weight:600;font-size:15px}.rs-line{display:block;max-width:560px;color:#4a4546;font-size:17px;line-height:1.5;margin-bottom:16px}
.homecpt .rs .btn,.rs-box .btn{background:#9b3a3f;border-color:#9b3a3f;box-shadow:none;padding:11px 22px;font-size:15px}
.rs-dots{display:flex;gap:2px;margin:10px 0 0 -8px}.rs-dots button{border:0;background:none;padding:10px 4px;cursor:pointer}.rs-dots button:before{content:"";display:block;width:22px;height:4px;border-radius:4px;background:rgba(70,60,62,.32)}.rs-dots button.on:before{background:#9b3a3f}
.rs-box{position:relative;border-radius:18px;overflow:hidden;margin-bottom:28px;background:#3a3234}
.rs-box .rs{position:relative;display:flex;align-items:center;min-height:270px}.rs-box .rs>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.rs-box .rs:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(40,32,34,.84) 0,rgba(40,32,34,.62) 50%,rgba(40,32,34,.1) 100%)}
.rs-box .rs>div{position:relative;z-index:1;padding:26px 30px 50px;max-width:620px}.rs-box .rs h2{color:#fff;font-size:clamp(24px,2.8vw,34px);line-height:1.18;margin:6px 0 8px;text-align:left}.rs-box .rs-tag{color:#f3dcd9}.rs-box .rs-line{color:#f4efec}
.rs-box .rs-dots{position:absolute;left:30px;bottom:10px;z-index:2}.rs-box .rs-dots button:before{background:rgba(255,255,255,.42)}.rs-box .rs-dots button.on:before{background:#fff}
#ofList{scroll-margin-top:190px}
.szn{padding:48px 0 20px!important}.szn h2{font-size:clamp(24px,2.6vw,32px);margin:0 0 22px;text-align:left}
.szg{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}.szc{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:var(--ink)}.szc:hover b{color:#9b3a3f}
.szc img{width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;display:block}.szc span{display:block;padding:20px 20px 24px}.szc small{display:block;color:#9b3a3f;font-weight:600;font-size:13.5px}.szc b{display:block;font-family:'Playfair Display',serif;font-size:21px;margin:6px 0 8px}.szc em{font-style:normal;color:var(--muted);font-size:15px;line-height:1.45;display:block}
.dls{margin:34px 0 34px}.dlh{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:16px}.dlh h2{font-size:clamp(22px,2.2vw,27px);margin:0;text-align:left}.dlh a{color:#9b3a3f;font-weight:600;text-decoration:none;white-space:nowrap}
.dlg{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}.dlc{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px 22px 24px;text-decoration:none;color:var(--ink);transition:border-color .15s}.dlc:hover{border-color:#9b3a3f}
.dlc small{color:#6a6062;font-size:13.5px}.dlc b{font-family:'Playfair Display',serif;font-size:20px;line-height:1.25;margin:8px 0 10px}.dlc span{color:var(--muted);font-size:15px;line-height:1.45;flex:1}.dlc i{font-style:normal;font-weight:600;color:#9b3a3f;margin-top:18px;font-size:15px}
@media(max-width:900px){.dlg{gap:16px;display:flex;overflow-x:auto;scroll-snap-type:x proximity;margin:0 -18px;padding:0 18px 6px;scroll-padding:0 18px;scrollbar-width:none}.dlg::-webkit-scrollbar{display:none}.dlc{flex:0 0 76%;scroll-snap-align:start}}
html.is-app .dls{display:none!important}
html.is-app .szn{display:none!important}
@media(max-width:900px){.rs-bg:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(40,32,34,.5),rgba(40,32,34,.72))}
.homecpt h1.rs-h1{font-size:13px!important;color:#f4efec;margin-bottom:10px!important}.homecpt .rs h2{color:#fff;font-size:27px}.homecpt .rs-tag{color:#f3dcd9;font-size:14px}.homecpt .rs-line{display:none}
.homecpt .rs-dots button:before{background:rgba(255,255,255,.45)}.homecpt .rs-dots button.on:before{background:#fff}
.rs-box .rs{min-height:300px;align-items:flex-end}.rs-box .rs:after{background:linear-gradient(180deg,rgba(40,32,34,.25),rgba(40,32,34,.86))}.rs-box .rs>div{padding:20px 18px 46px}.rs-box .rs-dots{left:18px}
.szg{gap:16px;display:flex;overflow-x:auto;scroll-snap-type:x proximity;margin:0 -18px;padding:0 18px 6px;scroll-padding:0 18px;scrollbar-width:none}.szg::-webkit-scrollbar{display:none}.szc{flex:0 0 74%;scroll-snap-align:start}}
"""
