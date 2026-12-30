# Thin rotating "updates" strips (one line each, tap to read) + "Cash you can carry" box.
# Reviewed 12 Dec 2026 – update or remove items as rules change.
import urllib.parse as _U, json

WA = "https://wa.me/919843121212?text="

def strip(items, label="Travel updates"):
    """items: (icon, title, subtitle, details_html, whatsapp_topic)"""
    out = []
    for k, (ic, t, sub, d, topic) in enumerate(items):
        wa = (f' <a href="{WA}{_U.quote("Hi The Real Tours and Travels, I have a question about: " + t + " – " + sub)}" target="_blank" rel="noopener">Ask us on WhatsApp</a>') if topic else ""
        out.append(f'<details class="mynote"{"" if k == 0 else " hidden"}><summary>{ic} <b>{t}</b> – {sub} <span class="rd">· Read</span></summary><p>{d}{wa}</p></details>')
    return ('<section class="vnwrap" style="padding:6px 0 10px"><div class="wrap"><div class="vnotes" role="region" aria-label="' + label + '">' + "".join(out) + '</div></div></section>')

STYLE = ('<style>.mynote{background:#f6f7f8;border:1px solid #e3e7ea;border-radius:999px;padding:0 16px;font-size:14px;color:#3a4652;animation:vnIn .45s ease}'
  '.mynote summary{cursor:pointer;list-style:none;padding:9px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.mynote summary::-webkit-details-marker{display:none}'
  '.mynote .rd{color:#8f1d24;font-weight:600}.mynote p{margin:0 0 10px;line-height:1.55}.mynote a{color:#8f1d24;font-weight:600}'
  '.mynote[open]{border-radius:14px}.mynote[open] summary{white-space:normal}.vnotes+.vnotes{margin-top:8px}@keyframes vnIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}</style>'
  '<script>document.querySelectorAll(".vnotes").forEach(function(w){var n=[].slice.call(w.querySelectorAll(".mynote")),i=0;if(n.length<2)return;'
  'setInterval(function(){if(n.some(function(x){return x.open;})||document.hidden)return;n[i].hidden=true;i=(i+1)%n.length;n[i].hidden=false;},4500);});</script>')

GOVT = [
  ("🇮🇳", "Govt of India", "TCS on overseas tour packages now 2%",
   'From <b>1 April 2026</b>, tax collected at source (TCS) on overseas tour packages is a flat <b>2%</b> of the package amount (earlier 5% up to ₹10 lakh and 20% above). '
   'TCS is not an extra cost – it is adjusted against your income tax when you file your return.', True),
  ("💵", "RBI rule", "foreign currency notes up to USD 3,000 per trip",
   'For a trip abroad you can buy foreign currency <b>notes</b> worth up to <b>USD 3,000</b> (or equal value in any currency) per person per trip. '
   'Carry the rest of your travel money on a forex card. Indian rupee notes: up to <b>₹25,000</b> per person out of India and back in.', True),
  ("🛬", "Coming back to India", "declare foreign cash above USD 5,000",
   'On return, fill the Currency Declaration Form at Indian customs if your foreign currency <b>notes</b> are more than <b>USD 5,000</b>, '
   'or notes plus travellers’ cheques together are more than <b>USD 10,000</b>.', False),
  ("🧳", "Travel within India", "no fixed cash limit, but carry proof",
   'There is no fixed limit on cash you can carry while travelling within India. For large amounts, keep proof of where the money came from '
   '(bank withdrawal slip or bill) – airport security can ask, and large sums can be referred to the Income Tax department.', False),
]
FLIGHT = [
  ("✈️", "Flight rule", "free change or cancel within 48 hours of booking",
   'Since <b>26 March 2026</b> (DGCA), airlines give a 48-hour “look-in” window after booking to cancel or change a ticket without a cancellation fee – '
   'you pay only any fare difference. For tickets booked directly on an airline website, this applies when the flight is at least 7 days away (domestic) or 15 days away (international). '
   'Taxes and airport charges are refundable even on non-refundable tickets.', True),
  ("🔋", "Flight rule", "power banks in cabin bag only, no use in flight",
   'DGCA rules: power banks and spare batteries go only in your <b>cabin bag</b>, never in check-in baggage, and must not be kept in the overhead bin. '
   'You cannot use a power bank to charge your phone, or charge the power bank itself, during the flight.', False),
  ("📝", "Flight rule", "name spelling fixed at no charge within 24 hours",
   'If you spot a spelling mistake in a passenger name, airlines must correct it without any charge when it is reported within 24 hours of booking (tickets booked on the airline website). '
   'Always check names exactly as in the passport.', True),
]
PASSPORT = [
  ("🛂", "Passport update", "passport needed via Nepal/Bhutan to other countries",
   'From <b>5 November 2026</b>, Indian citizens travelling to or coming back from a third country through the India–Nepal or India–Bhutan border need a valid passport. '
   'For a direct trip only to Nepal or Bhutan, other accepted ID rules continue.', True),
  ("👶", "Passport update", "birth certificate for children born after 1 Oct 2023",
   'For anyone born on or after <b>1 October 2023</b>, a birth certificate from the municipal or birth registrar is required as proof of date of birth for a passport.', True),
  ("📄", "Passport update", "address and parents’ names not printed",
   'New Indian passports no longer print your home address or parents’ names on the last page – the details stay in the passport office records. '
   'Keep a separate address proof handy where hotels or offices ask for it.', False),
]

def items(lst):
    return [(ic, t, sub, d, wa) for (ic, t, sub, d, wa) in lst]

# ---- cash you can carry (destination customs declaration thresholds) ----
# code -> (name, currency, declare-above text, usd_rate_if_pegged or None, note)
CASH = {
 "dubai-uae": ("UAE (Dubai)", "AED", "AED 60,000", 3.6725, "Gold and jewellery count towards the limit."),
 "oman": ("Oman", "OMR", "OMR 6,000", 0.3845, ""),
 "qatar": ("Qatar", "QAR", "QAR 50,000", 3.64, ""),
 "saudi-arabia": ("Saudi Arabia", "SAR", "SAR 40,000", 3.75, "Applies on arrival and departure."),
 "thailand": ("Thailand", "THB", "USD 20,000 in foreign currency", None, ""),
 "singapore": ("Singapore", "SGD", "SGD 20,000", None, "Declare before entering."),
 "malaysia": ("Malaysia", "MYR", "USD 10,000 (any currency)", None, ""),
 "indonesia-bali": ("Indonesia (Bali)", "IDR", "IDR 100 million", None, ""),
 "vietnam": ("Vietnam", "VND", "USD 5,000 or VND 15 million", None, ""),
 "sri-lanka": ("Sri Lanka", "LKR", "USD 15,000", None, ""),
 "nepal": ("Nepal", "NPR", "USD 5,000", None, "Indian ₹200 and ₹500 notes allowed up to ₹25,000 per person."),
 "maldives": ("Maldives", "MVR", "USD 10,000", None, ""),
 "mauritius": ("Mauritius", "MUR", "MUR 500,000", None, ""),
 "japan": ("Japan", "JPY", "¥1,000,000", None, ""),
 "south-korea": ("South Korea", "KRW", "USD 10,000", None, ""),
 "hong-kong": ("Hong Kong", "HKD", "HKD 120,000", None, ""),
 "china": ("China", "CNY", "USD 5,000 in foreign cash; Chinese yuan limit CNY 20,000", None, ""),
 "georgia": ("Georgia", "GEL", "GEL 30,000", None, ""),
 "schengen": ("Europe (Schengen)", "EUR", "€10,000", None, ""),
 "uk": ("United Kingdom", "GBP", "£10,000", None, ""),
 "usa": ("United States", "USD", "USD 10,000", 1.0, ""),
 "canada": ("Canada", "CAD", "CAD 10,000", None, ""),
 "australia": ("Australia", "AUD", "AUD 10,000", None, "Splitting cash to stay under the limit is an offence."),
 "new-zealand": ("New Zealand", "NZD", "NZD 10,000", None, ""),
}
TOUR_MAP = {"dubai-tour-package": "dubai-uae", "thailand-tour-package": "thailand", "singapore-tour-package": "singapore",
            "bali-tour-package": "indonesia-bali", "maldives-tour-package": "maldives", "europe-tour-package": "schengen", "sri-lanka-tour-package": "sri-lanka"}

CASH_JS = r"""<script>(function(){var D=__D__,T=__T__;
var m=location.pathname.match(/^\/(visa|tours)\/([^\/]+)\//),k=m?(m[1]==='tours'?(T[m[2]]||'india'):m[2]):'';
var host=document.querySelector('.vnwrap'),inHero=null;if(!host&&location.pathname==='/')host=document.querySelector('.fsec');if(!host){inHero=document.querySelector('main .hero .wrap > div');if(!inHero){host=document.querySelector('main > section');if(!host)return;}}
var opts=Object.keys(D).sort(function(a,b){return D[a][0]<D[b][0]?-1:1;}).map(function(x){return '<option value="'+x+'"'+(x===k?' selected':'')+'>'+D[x][0]+'</option>';}).join('');opts='<option value="india"'+(k==='india'?' selected':'')+'>Within India (domestic travel)</option>'+opts;
var s=document.createElement('div');s.style.padding='0 0 10px';
s.innerHTML='<div class="wrap"><details class="mynote cashbox"><summary>💵 <b>'+(k==='india'?'Cash you can carry within India':k&&D[k]?'Cash you can carry to '+D[k][0]:'How much cash can I carry abroad?')+'</b> – per person <span class="rd">· '+(k&&(D[k]||k==='india')?'Read':'Check')+'</span></summary></details></div>';
if(inHero){s.style.padding='14px 0 0';s.firstChild.classList.remove('wrap');inHero.appendChild(s);}else host.parentNode.insertBefore(s,host.nextSibling);
var mo=document.createElement('div');mo.className='cashmo';mo.hidden=true;mo.setAttribute('role','dialog');mo.setAttribute('aria-label','Cash you can carry');
mo.innerHTML='<div class="cashcard"><button type="button" class="cashx" aria-label="Close">×</button><h3>💵 Cash you can carry</h3><p class="cashsub">Per person, per trip</p>'+
 '<label>Select country<select class="cbx"><option value="">Select country</option>'+opts+'</select></label><div class="cbo"></div></div>';
document.body.appendChild(mo);
var st=document.createElement('style');st.textContent='.cashmo{position:fixed;inset:0;z-index:120;background:rgba(30,18,20,.42);display:grid;place-items:center;padding:16px}.cashmo[hidden]{display:none}'+
 '.cashcard{position:relative;background:#fff;border-radius:18px;max-width:440px;width:100%;max-height:85vh;overflow:auto;padding:22px 20px 18px;box-shadow:0 24px 60px rgba(40,15,18,.3);font-size:14.5px;color:#2a2223;line-height:1.55}'+
 '.cashcard h3{margin:0;font-size:19px}.cashsub{margin:2px 0 14px;color:#6b6b6b;font-size:13px}.cashcard label{display:block;font-weight:600;font-size:13px;color:#555}'+
 '.cashcard select{display:block;width:100%;margin:6px 0 14px;padding:10px 12px;border:1px solid #d6dce1;border-radius:10px;background:#f8f9fa;font:inherit;font-size:15px}'+
 '.cbo p{margin:0 0 10px}.cbo a{color:#8f1d24;font-weight:600}.cashx{position:absolute;right:10px;top:8px;border:0;background:none;font-size:26px;line-height:1;cursor:pointer;color:#777;padding:6px}';
document.head.appendChild(st);
s.querySelector('summary').addEventListener('click',function(e){e.preventDefault();mo.hidden=false;});
mo.querySelector('.cashx').onclick=function(){mo.hidden=true;};mo.addEventListener('click',function(e){if(e.target===mo)mo.hidden=true;});
document.addEventListener('keydown',function(e){if(e.key==='Escape')mo.hidden=true;});
var sel=mo.querySelector('.cbx'),o=mo.querySelector('.cbo');
function show(){if(sel.value==='india'){o.innerHTML='<p><b>🧳 Travel within India:</b> there is no fixed limit on how much cash you can carry. For large amounts, keep proof of where the money came from (bank withdrawal slip, bill or invoice) – airport security can ask, and large sums can be referred to the Income Tax department.</p><p>Tip: carry cash in your cabin bag and use UPI or cards where you can.</p>';return;}var d=D[sel.value];if(!d){o.innerHTML='<p>Choose the country you are travelling to.</p>';return;}
 o.innerHTML='<p><b>✈️ Leaving India:</b> foreign currency notes up to <b>USD 3,000</b>'+(d[3]&&d[1]!=='USD'?' (about <b>'+d[1]+' '+d[3].toLocaleString('en-IN')+'</b>)':'')+' per person per trip. Keep the rest of your money on a forex card. Indian rupee notes: up to <b>₹25,000</b>.</p>'+
 '<p><b>🛬 Arriving in '+d[0]+':</b> declare your cash at customs if you carry more than <b>'+d[2]+'</b> per person.'+(d[4]?' '+d[4]:'')+'</p>'+
 '<p><b>🇮🇳 Coming back:</b> declare foreign currency notes above USD 5,000 at Indian customs.</p><p><a href="/forex/">Get a forex card →</a></p>';}
sel.addEventListener('change',show);show();})();</script>"""

def cash_js():
    data = {k: [n, c, t, (round(3000 * r) if r else None), note] for k, (n, c, t, r, note) in CASH.items()}
    return CASH_JS.replace("__D__", json.dumps(data, ensure_ascii=False)).replace("__T__", json.dumps(TOUR_MAP))
