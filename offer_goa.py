"""Christmas / New Year lucky-draw offer (20–31 Dec 2026). Owner-approved terms – do not change them.
Hides itself after 31 Dec 2026 (IST); the winner line on /offers/ stays until 3 Jan 2027. Delete this file and its uses after that."""
UNTIL, NOTE_UNTIL = "2026-12-31", "2027-01-03"
WA = "https://wa.me/919843121212?text=Hi%2C%20I%20want%20to%20book%20an%20international%20holiday%20for%20the%20Goa%20lucky%20draw"

HIDE = """<script>(function(){var d=new Date(Date.now()+330*6e4).toISOString().slice(0,10);document.querySelectorAll('[data-goa-until]').forEach(function(x){if(d>x.dataset.goaUntil)x.remove();else x.hidden=false;});})();</script>"""


def section(root):
    import season
    if season.TODAY > NOTE_UNTIL:
        return ""
    return f"""<section class="goasec" id="goa-offer"><div class="wrap"><div class="goa" data-goa-until="{UNTIL}">
<img src="{root}img/h-goa.jpg" alt="Palm trees along a beach in Goa" width="1600" height="1000">
<div class="goat"><span class="goak">Christmas &amp; New Year offer · 20–31 December 2026</span><h2>Book an international holiday, win a Goa getaway!</h2>
<p>Book any international holiday package with The Real Tours and Travels between 20 and 31 December 2026. Every confirmed booking enters a lucky draw for a <b>free 2 Nights / 3 Days hotel stay in Goa for 2 adults</b>.</p>
<a class="btn gold" href="{WA}" target="_blank" rel="noopener">WhatsApp 9843121212 to book</a>
<h3>Terms</h3><ul><li>1 lucky winner, drawn on 2 January 2027 and announced on Instagram <a href="https://www.instagram.com/therealtoursandtravels/" target="_blank" rel="noopener">@therealtoursandtravels</a>.</li>
<li>Hotel stay only – flights, transfers and meals are not included.</li><li>Stay valid till 30 June 2027, subject to availability. Excludes peak dates (Christmas, New Year, long weekends).</li><li>Not transferable, no cash alternative.</li></ul>
<p class="goac">Call / WhatsApp <a href="tel:+919843121212">9843121212</a> · <a href="mailto:enquiry@therealtoursandtravels.com">enquiry@therealtoursandtravels.com</a> · <a href="https://www.therealtoursandtravels.com">www.therealtoursandtravels.com</a></p></div></div>
<p class="goan" data-goa-until="{NOTE_UNTIL}">Lucky draw winner announced 2 Jan 2027 on Instagram <a href="https://www.instagram.com/therealtoursandtravels/" target="_blank" rel="noopener">@therealtoursandtravels</a></p></div></section>{HIDE}"""


def popup(root):
    """Small bar on every page except home, once per visitor per day (not while the visitor is already reading the offer)."""
    import season
    if season.TODAY > UNTIL:
        return ""
    return f"""<aside class="goap" id="goaPop" hidden aria-label="Christmas and New Year offer"><a href="{root}offers/#goa-offer"><b>Christmas &amp; New Year offer</b><span>Book an international holiday by 31 Dec, win a Goa stay</span><i>See the offer ›</i></a><button type="button" aria-label="Close offer">×</button></aside>
<script>(function(){{var p=document.getElementById('goaPop'),d=new Date(Date.now()+330*6e4).toISOString().slice(0,10),K='trt_goa_pop';if(!p)return;
if(d>'{UNTIL}'||document.getElementById('goa-offer')){{p.remove();return;}}
try{{if(localStorage.getItem(K)===d){{p.remove();return;}}}}catch(e){{}}
function bye(){{p.remove();}}p.querySelector('button').onclick=bye;
function show(){{p.hidden=false;try{{localStorage.setItem(K,d);}}catch(e){{}}setTimeout(bye,15000);}}
/* on the home page wait until the booking box is scrolled past, so the popup never covers it */
var f=document.querySelector('.home-hero')&&document.querySelector('.fsec');
if(f&&!document.documentElement.classList.contains('is-app')){{var o=function(){{if(f.getBoundingClientRect().bottom<innerHeight*.5){{removeEventListener('scroll',o);show();}}}};addEventListener('scroll',o,{{passive:true}});}}
else setTimeout(show,2500);}})();</script>"""


CSS = """
.goasec{padding:22px 0 6px!important}.goa{display:grid;grid-template-columns:5fr 7fr;background:#faf8f5;border:1px solid var(--line);border-radius:18px;overflow:hidden}
.goa>img{width:100%;height:100%;object-fit:cover;object-position:64% 50%;display:block}.goat{padding:30px 34px 26px;color:#3a3234}
.goak{display:block;color:#9b3a3f;font-weight:600;font-size:15px}.goat h2{font-size:clamp(26px,3vw,38px);line-height:1.15;margin:8px 0 12px;text-align:left;text-wrap:balance;color:#3a3234}
.goat p{margin:0 0 16px;font-size:17px;line-height:1.55}.goat .btn{background:#9b3a3f;border-color:#9b3a3f;box-shadow:none;color:#fff}.goat h3{font-size:18px;margin:22px 0 6px;color:#3a3234}
.goat ul{margin:0 0 14px;padding-left:20px;font-size:15.5px;line-height:1.6}.goat a:not(.btn),.goan a{color:#8f1d24;font-weight:600}.goat .goac{font-size:15.5px;margin:0;overflow-wrap:anywhere}
.goan{margin:12px 2px 0;font-size:15.5px;color:#3a3234}
.goap{position:fixed;left:18px;bottom:18px;z-index:92;width:350px;background:#faf8f5;border:1px solid #e6dcda;border-radius:16px;box-shadow:0 14px 36px rgba(60,40,42,.2);display:flex}.goap[hidden]{display:none}
.goap a{flex:1;padding:14px 4px 14px 18px;text-decoration:none;color:#3a3234;line-height:1.4}.goap b,.goap span,.goap i{display:block}.goap b{color:#9b3a3f;font-size:15px}.goap span{font-size:15.5px}.goap i{font-style:normal;font-weight:600;font-size:14.5px;color:#8f1d24;margin-top:4px}
.goap button{border:0;background:none;color:#5a4f51;font-size:26px;line-height:1;width:46px;height:46px;cursor:pointer;flex:none}
@media(max-width:800px){.goa{grid-template-columns:1fr}.goa>img{height:210px}.goat{padding:22px 18px 20px}.goap{left:12px;right:90px;width:auto;bottom:14px}.goap a{padding:11px 0 11px 14px}.goap span{font-size:14.5px}}
@media(max-width:600px){body:has(.goap:not([hidden])) .jpop{bottom:136px}}
html.is-app .goap{bottom:calc(84px + env(safe-area-inset-bottom))}
"""
