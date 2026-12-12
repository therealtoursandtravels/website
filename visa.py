import re
"""Visa section: country checklists, Request Price button, secure document upload (Supabase)."""
import json

SB_URL = "https://byvytpxqqgjschknqpms.supabase.co"
# Public (anon) key – safe to embed; database only allows insert, storage only allows upload.
SB_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJ5dnl0cHhxcWdqc2Noa25xcG1zIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTQ5MzM0NDMsImV4cCI6MjExMDUwOTQ0M30.AyJHMAk3jHQM7GahMLLxxWYT0-mr5SUnzrhAm0J2ZGA"

COMMON = ["Original passport valid for at least 6 months from the return date, with at least 2 blank pages",
          "Copies of old passports, if any"]
FIN = ["Bank statements for the last 6 months (signed and stamped by the bank)",
       "Income tax returns (ITR) for the last 2–3 years"]
JOB = ["Salaried: salary slips (last 3 months) and leave/NOC letter from employer",
       "Self-employed: business proof (GST certificate / Shop Act / company registration)",
       "Students: school or college ID and bonafide letter; retired: pension proof"]
TRIP = ["Confirmed return flight booking", "Hotel bookings for the whole stay", "Day-wise travel itinerary"]

GST_STATES = [("01","Jammu and Kashmir"),("02","Himachal Pradesh"),("03","Punjab"),("04","Chandigarh"),("05","Uttarakhand"),("06","Haryana"),
 ("07","Delhi"),("08","Rajasthan"),("09","Uttar Pradesh"),("10","Bihar"),("11","Sikkim"),("12","Arunachal Pradesh"),("13","Nagaland"),("14","Manipur"),
 ("15","Mizoram"),("16","Tripura"),("17","Meghalaya"),("18","Assam"),("19","West Bengal"),("20","Jharkhand"),("21","Odisha"),("22","Chhattisgarh"),
 ("23","Madhya Pradesh"),("24","Gujarat"),("26","Dadra and Nagar Haveli and Daman and Diu"),("27","Maharashtra"),("29","Karnataka"),("30","Goa"),
 ("31","Lakshadweep"),("32","Kerala"),("33","Tamil Nadu"),("34","Puducherry"),("35","Andaman and Nicobar Islands"),("36","Telangana"),
 ("37","Andhra Pradesh"),("38","Ladakh")]
GST_STATE_OPTS = ('<option value="27">Maharashtra</option>' + "".join(f'<option value="{c}">{n}</option>' for c, n in sorted(GST_STATES, key=lambda x: x[1]) if c != "27")
                  + '<option value="OUT">Outside India (NRI / foreign client)</option>')

VISA_CENTRE_CODES = {"schengen", "uk", "usa", "canada", "australia"}  # visa needs a visit to a visa centre / consulate

COUNTRIES = [
 ("uae", "🇦🇪", "Dubai / UAE", "E-visa, usually processed online",
  ["Clear colour scan of passport front and back pages", "Recent passport-size photo with white background",
   "PAN card copy", "Return flight booking", "Hotel booking or address in the UAE"]),
 ("thailand", "🇹🇭", "Thailand", "Entry rules for Indians change often – we confirm the latest",
  COMMON[:1] + ["Recent passport-size photo with white background", "Return flight booking", "Hotel bookings",
   "Recent bank statement showing sufficient funds"]),
 ("singapore", "🇸🇬", "Singapore", "E-visa through an authorised agent",
  COMMON[:1] + ["Recent photo, 35 × 45 mm, white background, matte finish", "Visa application form (we fill it for you)",
   "Covering letter", "Return flight booking and hotel bookings", "Recent bank statements",
   "For business visits: invitation letter from the Singapore company"]),
 ("malaysia", "🇲🇾", "Malaysia", "eVisa / entry rules confirmed before booking",
  COMMON[:1] + ["Recent photo with white background", "Return flight booking", "Hotel bookings", "Recent bank statement"]),
 ("vietnam", "🇻🇳", "Vietnam", "E-visa, processed online",
  ["Clear colour scan of passport bio page", "Recent passport-size photo with white background",
   "Travel dates and entry/exit airport", "Hotel address in Vietnam"]),
 ("schengen", "🇪🇺", "Europe (Schengen)", "Appointment at the visa centre with biometrics",
  COMMON + ["2 recent photos, 35 × 45 mm, white background (80% face)", "Covering letter explaining the purpose of travel"] + FIN + JOB + TRIP +
  ["Travel insurance covering the whole Schengen stay, minimum €30,000 medical cover"]),
 ("uk", "🇬🇧", "United Kingdom", "Online application, then biometrics at the visa centre",
  COMMON + FIN + JOB + TRIP + ["For visiting family: invitation letter and host's ID / visa status"]),
 ("usa", "🇺🇸", "United States", "DS-160 form, then interview at the consulate",
  COMMON + ["Digital photo, 2 × 2 inch (51 × 51 mm), white background", "DS-160 confirmation page (we prepare it)",
   "Appointment and visa fee receipt"] + FIN + JOB + ["Proof of ties to India (property, family, job)", "Travel plan / itinerary"]),
 ("canada", "🇨🇦", "Canada", "Online application, then biometrics",
  COMMON + ["Digital photo as per Canada specifications"] + FIN + JOB + TRIP + ["For visiting family: invitation letter and host's status proof"]),
 ("australia", "🇦🇺", "Australia", "Online application",
  COMMON + ["Recent passport-size photo"] + FIN + JOB + TRIP),
 ("japan", "🇯🇵", "Japan", "Application through an authorised agency",
  COMMON + ["Recent photo, 45 × 35 mm, white background", "Visa application form (we fill it for you)"] + FIN + JOB + TRIP),
]


PASSPORT = [
 ('fresh', '🆕', 'Fresh Passport (Adult)', 'Online application, then appointment at the Passport Seva Kendra and police verification. Carry originals plus one set of self-attested copies', ["Proof of present address (any one): Aadhaar / e-Aadhaar, Voter ID, electricity / water / telephone / gas bill, bank passbook or account statement with photo, income tax assessment order, registered rent agreement, or your spouse's passport (if your address is the same)", 'Proof of date of birth (any one): birth certificate from the Registrar of Births and Deaths / Municipal Corporation, school leaving / transfer / matriculation certificate, PAN card, driving licence, Voter ID, LIC or public-company policy bond, or service record / pay pension order (government employees and pensioners)', 'Aadhaar is accepted as address proof, but not as proof of date of birth under the 2025 passport rules', '10th marksheet or higher qualification certificate, if you have one – for non-ECR status', 'Name change documents (gazette notification or marriage certificate), if your name differs across documents', 'Government / PSU employees: Identity Certificate (Annexure A) or No Objection Certificate (Annexure B) from your office', 'Appointment confirmation (we book it and fill the application for you)', "Your name, date of birth and parents' names should match on every document – we check this before your appointment"]),
 ('renewal', '🔁', 'Passport Renewal / Re-issue', 'When your passport has expired, is about to expire or the pages are full', ['Original old passport', 'Self-attested copies of the first two and last two pages of the old passport (including ECR / non-ECR page)', 'Proof of present address, if it has changed since your last passport', 'Name change documents (marriage certificate / gazette notification), if applicable']),
 ('minor', '👶', 'Passport for Minors (below 18) – both parents', 'Both parents give consent by signing the declaration (Annexure D). Ideally both parents come to the appointment with the child', ['Birth certificate of the child – for children born on or after 1 October 2023 this is the only accepted proof of date of birth', 'Children born before 1 October 2023 may instead use another accepted proof, such as a school leaving certificate', 'Proof of present address in the name of either parent', "Self-attested copies of both parents' passports (first two and last two pages), if they hold passports", 'Annexure D – declaration signed by both parents (we prepare it)', "If the child's name is to be printed with a surname different from the parents', supporting documents – we advise"]),
 ('minorsingle', '👩\u200d👦', 'Minor – Single Parent / One Parent Unavailable', "A child's passport can still be issued when only one parent can apply – the documents depend on the situation. We prepare the right declaration for your case", ['Birth certificate of the child – for children born on or after 1 October 2023 this is the only accepted proof of date of birth', 'Proof of present address and passport copy (if any) of the parent who is applying', 'One parent has passed away: Annexure D signed by the surviving parent, plus the death certificate of the other parent', "Divorced or separated: Annexure C – declaration by the applying parent, plus a copy of the divorce decree or custody order, if one exists. If custody is being disputed in court, the court's permission may be needed", "Unmarried / single parent, or the other parent's whereabouts are unknown: Annexure C – declaration by the applying parent. Only one parent's name needs to be printed on the passport", 'Other parent gives consent but cannot come: declaration signed by both parents (Annexure D)', 'Legal guardian applying: guardianship order from the court plus Annexure D', 'Annexure formats are updated from time to time – we always use the current format from Passport Seva and confirm the exact documents for your case']),
 ('tatkaal', '⚡', 'Tatkaal (Urgent) Passport', 'Faster processing on payment of the Tatkaal fee', ['All documents required for a fresh passport or re-issue', 'Additional identity proofs as required under the Tatkaal scheme – we confirm the exact list for your case', 'Proof of present address']),
 ('lost', '🧾', 'Lost / Damaged Passport', 'Re-issue of a lost, stolen or damaged passport', ['Police report / FIR for a lost or stolen passport (original)', 'Damaged passport (original), if applicable', 'Copy of the old passport, if available', 'Proof of present address and date of birth', 'Affidavit / declaration explaining how the passport was lost or damaged (we prepare it)']),
]

# ---- Visa & entry requirements for Indian passport holders (researched Nov 2026; reviewed weekly) ----
from entry import UPDATES, NEW_COUNTRIES, ENTRY, GROUPS, SCHENGEN_EXTRA, WHEN, BIOMETRICS, CARD_WHEN, EXPRESS
COUNTRIES = [(c, f, n, UPDATES[c][0] if c in UPDATES else how,
              (UPDATES[c][1] if c in UPDATES and UPDATES[c][1] is not None else docs) + ([SCHENGEN_EXTRA] if c == "schengen" else []))
             for (c, f, n, how, docs) in COUNTRIES] + NEW_COUNTRIES

# Notice banner on /visa/ – Malaysia visa rule for Indians from 1 Jan 2027 (added 28 Nov 2026; remove once outdated)
import urllib.parse as _U
_NOTES = [  # (flag, headline, details) – visa updates for Indian travellers, reviewed 12 Dec 2026; remove once outdated
  ("🇲🇾", "Update from Malaysia – visa needed from 1 Jan 2027",
   'Indian passport holders can enter Malaysia without a visa only until <b>31 December 2026</b>. For travel on or after <b>1 January 2027</b>, '
   'a Malaysia visa is needed before you travel. Applications open from 1 December 2026 – apply at least 3–4 weeks before travel.', "Malaysia trip in 2027"),
  ("🇹🇭", "Update from Thailand – tourist stay now up to 30 days",
   'Since <b>15 September 2026</b>, Indian passport holders visiting Thailand for tourism can stay up to <b>30 days</b> without a visa (earlier 60 days). '
   'For a longer stay, or for business or study, a Thailand visa is needed before you travel. The Thailand Digital Arrival Card must be completed before arrival.', "Thailand trip"),
  ("🇩🇪", "Update from Germany & France – no transit visa for layovers",
   'Indian passport holders changing flights at airports in <b>France</b> (from 10 April 2026) and <b>Germany</b> (from 3 June 2026) no longer need an airport transit visa, '
   'as long as they stay in the airport transit area. To leave the airport or travel within Europe, a Schengen visa is still needed.', "flight with a layover in Europe"),
  ("🇪🇺", "Update from Europe – fingerprints & photo at the border",
   'Since <b>10 April 2026</b>, all Schengen countries record your fingerprints and photo at the border on your first entry (children under 12 are not fingerprinted). '
   'Keep extra time at immigration. Indian travellers still need a Schengen visa before travel.', "Europe trip"),
]
_WA = "https://wa.me/919843121212?text="
MY_BANNER = ('<section style="padding:6px 0 10px"><div class="wrap"><div class="vnotes" role="region" aria-label="Visa updates">'
  + "".join(
    f'<details class="mynote"{"" if k == 0 else " hidden"}><summary>{fl} <b>{h.split(" – ")[0]}</b> – {h.split(" – ")[1]} <span class="rd">· Read</span></summary>'
    f'<p>{d} <a href="{_WA}{_U.quote("Hi The Real Tours and Travels, I am planning a " + t + ". Please help me with the visa.\nTravellers: \nTravel date: ")}" target="_blank" rel="noopener">Enquire on WhatsApp</a></p></details>'
    for k, (fl, h, d, t) in enumerate(_NOTES))
  + '</div></div></section>'
  '<style>.mynote{background:#f6f7f8;border:1px solid #e3e7ea;border-radius:999px;padding:0 16px;font-size:14px;color:#3a4652;animation:vnIn .45s ease}'
  '.mynote summary{cursor:pointer;list-style:none;padding:9px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.mynote summary::-webkit-details-marker{display:none}'
  '.mynote .rd{color:#8f1d24;font-weight:600}.mynote p{margin:0 0 10px;line-height:1.55}.mynote a{color:#8f1d24;font-weight:600}'
  '.mynote[open]{border-radius:14px}.mynote[open] summary{white-space:normal}@keyframes vnIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}</style>'
  '<script>(function(){var n=[].slice.call(document.querySelectorAll(".vnotes .mynote")),i=0;if(n.length<2)return;'
  'setInterval(function(){if(n.some(function(x){return x.open;})||document.hidden)return;n[i].hidden=true;i=(i+1)%n.length;n[i].hidden=false;},4500);})();</script>')

def passport_page(PHONE, PHONE_RAW, EMAIL, seal, cta_band):
    return visa_page(PHONE, PHONE_RAW, EMAIL, seal, cta_band, mode="passport")

_CLEAN = [
    (re.compile(r"\s*\((?:we|our)[^)]*\)", re.I), ""),            # "(we fill it for you)", "(we apply for you)"
    (re.compile(r"\s*[–-]\s*we (?:will |can )?(?:advise|check|apply|fill|book|prepare)[^.;]*", re.I), ""),
    (re.compile(r"\bfree,?\s*", re.I), ""),
    (re.compile(r"\b(?:filled|applied)\s+online\b", re.I), "submitted"),
    (re.compile(r",?\s*\bonline\b", re.I), ""),
    (re.compile(r"\s*\(for the e-?visa\)", re.I), ""),
    (re.compile(r"\s*[–-]\s*,", re.I), " –"),
    (re.compile(r"\s*[–-]\s*$"), ""),
    (re.compile(r"\s{2,}"), " "),
]
_DROP = re.compile(r"visa on arrival|e-?VOA|\be-?visa\b|\bVFS\b", re.I)
def clean_docs(docs):
    out = []
    for d in docs:
        if _DROP.search(d):
            continue
        for rx, rp in _CLEAN:
            d = rx.sub(rp, d)
        d = d.strip(" ,–-")
        if d:
            out.append(d[0].upper() + d[1:] if not (len(d) > 1 and d[1].isupper()) else d)
    return out

def wa_free(n, card):
    import urllib.parse as U
    return "https://wa.me/919843121212?text=" + U.quote(f"Hi The Real Tours and Travels, I am travelling to {n}. Please help me with the entry requirements" + (f" and the {card}" if card else "") + ".\nTravellers: \nTravel date: ")

def load_rates():
    import json, os
    try:
        return json.load(open(os.path.join(os.path.dirname(__file__), "rates.json")))
    except Exception:
        return {"passport": {}, "visa": {}}

def inr(v):
    return "₹" + f"{int(v):,}".replace(",", ",") if v is not None else ""

def pass_box(c, rate):
    g = rate["govt_fee"]; sc = rate["service_charge"]; g60 = rate.get("govt_fee_60")
    alt = f'<small>60-page booklet: {inr(g60 + sc)} per form</small>' if g60 else ""
    return (f'<div class="vprice vrates"><div class="vrt"><div class="vrow"><span>Total per form</span><b class="ptotal">{inr(g + sc)}</b></div>'
            f'<small>36-page booklet · includes government fee and our service charge with GST</small>{alt}</div>'
            f'<button type="button" class="btn gold" data-papply="{c}">Apply now</button></div>')

def price_box(rate, wa, label):
    g = (rate or {}).get("govt_fee"); sc = (rate or {}).get("service_charge"); gn = (rate or {}).get("govt_note"); gt = (rate or {}).get("govt_fee_text")
    if g is None and sc is None and not gt:
        return f'<div class="vprice"><span>Price</span><a class="btn gold" href="{wa}" target="_blank" rel="noopener">Request Price</a></div>'
    rows = ""
    if g is not None or gt:
        rows += f'<div class="vrow"><span>{label}</span><b>{inr(g) if g is not None else gt}</b></div>' + (f'<small>{gn}</small>' if gn else "")
    incl = (rate or {}).get("service_incl_gst"); per = (rate or {}).get("per") or "per form"
    rows += (f'<div class="vrow"><span>Our service charge</span><b>{inr(sc)} <em>{per} · {"incl. GST" if incl else "+ 18% GST"}</em></b></div>' if sc is not None
             else '<div class="vrow"><span>Our service charge</span><b class="ask">on request</b></div>')
    return f'<div class="vprice vrates"><div class="vrt">{rows}</div><a class="btn gold" href="{wa}" target="_blank" rel="noopener">Apply / Enquire</a></div>'

def finder_rows(ITEMS, cat):
    """Visa options per country, exactly as shown in the 'Find your visa' search and the upload form."""
    rows = []
    for k in cat["countries"]:
        rows.append({"n": k["name"], "f": k["flag"], "c": k["code"], "j": k["jur"], "o": k["options"]})
    sg = cat["schengen"]
    for (n, f, jur, proc) in sg["countries"]:
        sp = sg.get("prices", {}).get(n)
        rows.append({"n": n + " (Schengen)", "f": f, "c": "schengen", "j": [jur],
                     "o": [{"name": o, "entry": "Single / Multiple", "stay": "Up to 90 days in any 180 days", "validity": "As decided by the embassy",
                            "proc": proc, "type": "Biometrics at visa centre", "price": sp, "note": sg.get("fee_note")} for o in sg["options"]]})
    have = {r["c"] for r in rows}
    for (c, f, n, _, _) in ITEMS:
        if c in have or c in ("schengen", "nepal"):
            continue
        card = ENTRY.get(c, ("visa",))[0] == "card"
        rows.append({"n": n, "f": f, "c": c, "j": ["All India"], "o": [{"name": "Arrival card / travel permit" if card else "Tourist visa",
                     "entry": "Single", "stay": "As per travel dates", "validity": "As decided by the authorities", "proc": "Confirmed on enquiry",
                     "type": "Arrival card" if card else "Visa", "price": None}]})
    rows.sort(key=lambda r: r["n"])
    return rows

def load_catalog():
    import json as _j, os as _o
    return _j.load(open(_o.path.join(_o.path.dirname(__file__), "visa_catalog.json")))

def pay_catalog():
    """Server-side price list for online payments (/pay_catalog.json). The `payments` edge function reads it, so the
    amount a customer pays is always the price shown on the website – the customer can never type or change it."""
    cat = load_catalog()
    sc = cat.get("service_charge") or 0
    scg = round(sc * (1 + cat.get("service_gst_pct", 18) / 100)) if sc else 0
    items = [it for it in COUNTRIES]
    names = {c: n for (c, _, n, _, _) in items}
    rows = finder_rows(items, cat)
    visa = {}
    for c, n in names.items():
        opts = [{"key": r["n"] + "|" + o["name"] + "|" + (o.get("entry") or ""), "label": r["n"] + " – " + o["name"] + (f' ({o["entry"]})' if o.get("entry") and o["entry"] != "—" else ""), "each": int(o["price"]) + scg}
                for r in rows if r["c"] == c for o in r["o"] if o.get("price")]
        if opts:
            visa[n] = opts
    rates = load_rates().get("passport", {})
    passport = {}
    for (c, _, n, _, _) in PASSPORT:
        r = rates.get(c) or {}
        if r.get("govt_fee") is None or r.get("service_charge") is None:
            continue
        passport[n] = {"each36": int(r["govt_fee"] + r["service_charge"]),
                       "each60": int(r["govt_fee_60"] + r["service_charge"]) if r.get("govt_fee_60") else None}
    return {"_about": "Generated by build.py – do not edit. Prices used by online payments (Supabase function `payments`).",
            "visa": visa, "passport": passport}

def visa_finder(ITEMS):
    """Country + jurisdiction search with visa-option cards (reads visa_catalog.json)."""
    import json as _j
    cat = load_catalog()
    docs = {c: ([f"⏱️ <b>When to apply:</b> {WHEN[c]}"] if c in WHEN else []) + clean_docs(d) for (c, _, _, _, d) in ITEMS}
    names = {c: n for (c, _, n, _, _) in ITEMS}
    rows = finder_rows(ITEMS, cat)
    opts = "".join(f'<option value="{i}">{r["f"]} {r["n"]}</option>' for i, r in enumerate(rows))
    data = _j.dumps({"sc": cat.get("service_charge"), "gst": cat.get("service_gst_pct", 18), "rows": rows, "docs": docs, "names": names}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<section id="find" class="vfind-sec"><div class="wrap">
<div class="head"><span class="kicker">Find your visa</span><h2>Check visa options &amp; prices</h2><p class="lead">Choose the country and your jurisdiction (where you apply from) to see every visa option – stay, validity, processing time and price per applicant.</p></div>
<form class="vfind" id="vfind" onsubmit="return false">
<label><span>Select country</span><select id="vf_c" required><option value="">Select country</option>{opts}<option value="other">🌐 Other country</option></select></label>
<label><span>Select jurisdiction</span><select id="vf_j" disabled><option value="">Select jurisdiction</option></select></label>
<button class="btn gold" id="vf_go" type="submit">Apply Visa</button></form>
<p class="vmsg" id="vf_msg" role="status" aria-live="polite"></p>
<div class="vcards" id="vf_out"></div>
</div></section>
<script>
(function(){{const D=window.VFD={data};const showUp=()=>{{const u=document.getElementById('upload');if(u&&u.hidden)u.hidden=false;}};window.rttShowUpload=showUp;if(/^#(upload|pay|vgroup)/.test(location.hash))setTimeout(()=>{{showUp();const t=document.querySelector(location.hash);if(t)t.scrollIntoView();}},50);document.addEventListener('click',e=>{{const l=e.target.closest('a[href^="#upload"],a[href^="#pay"],a[href^="#vgroup"]');if(l)showUp();}},true);const $=i=>document.getElementById(i),c=$('vf_c'),j=$('vf_j'),out=$('vf_out'),msg=$('vf_msg');
const esc=s=>String(s).replace(/[&<>"]/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[m]);
const inr=n=>'₹'+Number(n).toLocaleString('en-IN');
c.addEventListener('change',()=>{{out.innerHTML='';msg.textContent='';const r=D.rows[c.value];
 if(c.value==='other'){{j.innerHTML='<option>All India</option>';j.disabled=true;return;}}
 j.innerHTML=r?(r.j.length>1?'<option value="">Select jurisdiction</option>':'')+r.j.map(x=>'<option>'+esc(x)+'</option>').join(''):'<option value="">Select jurisdiction</option>';j.disabled=!r;}});
function wa(t){{return 'https://wa.me/919843121212?text='+encodeURIComponent(t);}}
$('vfind').addEventListener('submit',()=>{{msg.className='vmsg';msg.textContent='';
 if(c.value==='other'){{showUp();const sel=document.querySelector('select[name=country]');if(sel){{sel.value='Other';sel.dispatchEvent(new Event('change'));}}document.getElementById('upload').scrollIntoView({{behavior:'smooth'}});return;}}
 const r=D.rows[c.value];if(!r){{msg.textContent='Please select a country.';msg.classList.add('err');c.focus();return;}}
 if(!j.value){{msg.textContent='Please select your jurisdiction.';msg.classList.add('err');j.focus();return;}}
 const dl=(D.docs[r.c]||[]).map(x=>'<li>'+x+'</li>').join('');
 out.innerHTML='<p class="vfcount">'+r.f+' <b>'+esc(r.n)+'</b> · '+esc(j.value)+' · '+r.o.length+' option'+(r.o.length>1?'s':'')+'</p>'+r.o.map((o,i)=>{{
  const scg=D.sc?Math.round(D.sc*(1+D.gst/100)):0;
  const p=o.price?'<div class="vcpl"><span>Visa price</span><b class="vfp">'+inr(o.price)+'</b><small>per applicant</small></div>'+(D.sc?'<div class="vcpl vcsc"><span>Service charge</span><b>'+inr(D.sc)+' + '+D.gst+'% GST</b><small>per applicant</small></div><div class="vcpl vctot"><span>Total</span><b>'+inr(o.price+scg)+'</b><small>per applicant, incl. GST</small></div>':'')+(o.note?'<p class="vcnote">'+esc(o.note)+'</p>':''):'<b class="vfp vfp-r">Price on request</b><small>per applicant</small>';
  return '<article class="vcard"><div class="vctop"><h3>'+esc(o.name)+'</h3><span class="vcent">'+esc(o.entry)+'</span></div>'+
  '<dl><div><dt>Stay period</dt><dd>'+esc(o.stay)+'</dd></div><div><dt>Visa validity</dt><dd>'+esc(o.validity)+'</dd></div><div><dt>Processing time</dt><dd>'+esc(o.proc)+'</dd></div><div><dt>Visa type</dt><dd>'+esc(o.type)+'</dd></div><div><dt>Jurisdiction</dt><dd>'+esc(j.value)+'</dd></div></dl>'+
  '<div class="vcprice'+(o.price?' vcp2':'')+'">'+p+'</div>'+
  '<details class="vcdocs"><summary>📄 Document checklist</summary><ul class="ticks">'+(dl||'<li>We share the exact checklist on WhatsApp.</li>')+'</ul></details>'+
  '<div class="vcbtn"><button type="button" class="btn outline" data-share="'+i+'">Share quote</button>'+(o.price?'':'<a class="btn ghost" target="_blank" rel="noopener" href="'+wa('Hi The Real Tours and Travels, please share the price for: '+r.n+' – '+o.name+' ('+o.entry+'), jurisdiction '+j.value+'. Travellers:  Travel date: ')+'">Get price</a>')+'<button type="button" class="btn gold" data-apply="'+i+'">Apply now</button></div></article>';}}).join('')+
  '<p class="meta vfnote">Visa price per applicant includes the embassy / government fee unless stated otherwise. Our service charge of ₹250 + 18% GST per applicant is shown separately. Embassy fees and processing times are set by the embassy and can change – we confirm everything before you pay.</p>';
 out.scrollIntoView({{behavior:'smooth',block:'start'}});
 out.querySelectorAll('[data-share]').forEach(b=>b.addEventListener('click',()=>{{const o=r.o[b.dataset.share];
  const t=r.n+' – '+o.name+'\\nEntry: '+o.entry+'\\nStay: '+o.stay+'\\nValidity: '+o.validity+'\\nProcessing: '+o.proc+'\\nVisa price: '+(o.price?inr(o.price)+' per applicant'+(D.sc?'\\nService charge: '+inr(D.sc)+' + '+D.gst+'% GST per applicant\\nTotal: '+inr(o.price+Math.round(D.sc*(1+D.gst/100)))+' per applicant':'')+(o.note?' ('+o.note+')':''):'on request')+'\\n\\nThe Real Tours and Travels · Call/WhatsApp 98431 21212\\nwww.therealtoursandtravels.com/visa/';
  if(navigator.share)navigator.share({{title:'Visa quote',text:t}}).catch(()=>{{}});else window.open(wa(t),'_blank');}}));
 out.querySelectorAll('[data-apply]').forEach(b=>b.addEventListener('click',()=>{{const o=r.o[b.dataset.apply];
  const sel=document.querySelector('select[name=country]');const nm=D.names[r.c];
  showUp();  if(window.rttQuote)window.rttQuote.set(+c.value,+b.dataset.apply);else if(sel&&nm){{sel.value=nm;sel.dispatchEvent(new Event('change'));}}
  const vt=document.querySelector('select[name=visa_type]');if(vt){{const m=/business/i.test(o.name)?'Business':/family/i.test(o.name)?'Visiting family / friends':/student/i.test(o.name)?'Student':/transit/i.test(o.name)?'Transit':'Tourist';[...vt.options].forEach(x=>{{if(x.text===m)vt.value=x.value;}});}}
  const nt=document.querySelector('#vform textarea[name=notes]');if(nt&&!nt.value)nt.value='Visa option: '+r.n+' – '+o.name+' ('+o.entry+'), jurisdiction '+j.value;
  document.getElementById('upload').scrollIntoView({{behavior:'smooth'}});}}));
}});}})();
</script>"""

def visa_page(PHONE, PHONE_RAW, EMAIL, seal, cta_band, mode="visa"):
    P = mode == "passport"
    ITEMS = PASSPORT if P else COUNTRIES
    RATES = load_rates().get("passport" if P else "visa", {})
    if P:
        tabs = "".join(f'<button type="button" class="vtab{" on" if i==0 else ""}" data-c="{c}">{f} {n}</button>' for i,(c,f,n,_,_) in enumerate(ITEMS))
    else:
        # group the destinations by what Indian travellers need: nothing in advance / online / a visa
        ITEMS = [it for g, _ in GROUPS for it in ITEMS if it[0] not in ("nepal", "qatar", "srilanka") and ENTRY.get(it[0], ("visa",))[0] == g]
        tabs = ""
        for g, gl in GROUPS:
            row = "".join(f'<button type="button" class="vtab" data-c="{c}">{f} {n}</button>' for (c, f, n, _, _) in ITEMS if ENTRY.get(c, ("visa",))[0] == g)
            tabs += f'<div class="vgrp vg-{g}"><span class="vgl">{gl}</span><div class="vgrow">{row}</div></div>'
        tabs = tabs.replace('class="vtab"', 'class="vtab on"', 1)
    panels = ""
    for i,(c,f,n,how,docs) in enumerate(ITEMS):
        lis = "".join(f"<li>{d}</li>" for d in (docs if P else clean_docs(docs)))
        g, badge, card = ENTRY.get(c, ("visa", "Visa required", None)) if not P else ("visa", "", None)
        badges = ""
        free = (not P) and g == "card"
        wa = "https://wa.me/919843121212?text=" + ("Hi%20The%20Real%20Tours%20and%20Travels%2C%20please%20share%20the%20price%20for%20" + n.replace(" ","%20").replace("/","%2F").replace("(","").replace(")","") + ("." if P else "%20visa.%20Travellers%3A%20%20Travel%20date%3A%20"))
        panels += f"""<div class="vpanel" data-c="{c}"{'' if i==0 else ' hidden'}>
<div class="vhead"><div><h3>{f} {n}</h3>{badges}{f'<p class="meta">{how}</p>' if P else ''}{f'<p class="vwhen">⏱️ <b>When to apply:</b> {WHEN[c]}.</p>' if (not P and c in WHEN) else ''}{f'<p class="vwhen">⏱️ <b>When to apply:</b> {CARD_WHEN[c]}.</p>' if (not P and c in CARD_WHEN) else ''}{f'<p class="vwhen">⚡ <b>Express visa:</b> {EXPRESS[c]}.</p>' if (not P and c in EXPRESS) else ''}{f'<p class="vwhen">🖐️ <b>Biometrics:</b> {BIOMETRICS[c]}.</p>' if (not P and c in BIOMETRICS) else ''}</div>
{pass_box(c, RATES[c]) if (P and RATES.get(c) and RATES[c].get("govt_fee") is not None) else price_box(RATES.get(c), wa_free(n, card) if free else wa, "Government fee" if P else "Embassy / visa fee")}</div>
<p class="meta" style="margin:8px 0 0">{"Price = our service fee + 18% GST." if free else ("Tap <b>Apply now</b> to upload your documents and pay online." if P else "Price = government / embassy fee (no GST) + our service fee + 18% GST on the service fee. Rupee amounts are approximate – the embassy charges at its exchange rate on the day.")}</p><h4>Documents required</h4><ul class="ticks">{lis}</ul>
{"" if P or free or not card else f'<p class="meta">📲 The {card} is also required before you land.</p>'}<p class="meta">{"Requirements are set by Passport Seva (Ministry of External Affairs) and can change. We confirm the final checklist for your case before you apply." if P else "Rules for Indian passport holders – last checked November 2026 and reviewed every week. Requirements can change and may differ for business, student or family visits; we confirm the final checklist for your case before you travel."}</p>
{'<p class="meta">🛡️ Schengen visas need travel insurance with at least €30,000 medical cover. <a href="../insurance/?cover=schengen#ins-form">Get a Schengen insurance quote →</a></p>' if c=="schengen" and not P else ""}{"" if free else f'<p><a class="btn outline" href="#upload" data-pick="{c}">Upload documents for {n}</a></p>'}</div>"""
    opts = "".join(f'<option value="{n}">{n}</option>' for (_,_,n,_,_) in ITEMS) + ('' if P else '<option value="Other">Other country – type below</option>')
    other_list = ""
    if not P:
        # Any destination not listed: customer types it, then requests the checklist/price or uploads documents.
        tabs = tabs.replace('</div></div>', '<button type="button" class="vtab" data-c="other">🌐 Other country</button></div></div>', 1)
        tabs = tabs[:tabs.rfind('</div></div>')] + '<button type="button" class="vtab" data-c="othercard">🌐 Other country</button></div></div>'
        panels += """<div class="vpanel" data-c="othercard" hidden>
<div class="vhead"><div><h3>🌐 Other country – arrival card / travel permit</h3><p class="meta">Need an arrival card, travel permit or travel registration for a country not listed above? Type the country to request the requirements and price.</p></div></div>
<div class="vother"><label>Which country are you visiting?<input id="voc_country" maxlength="60" autocomplete="off" placeholder="e.g. Japan, Taiwan, Cambodia"></label>
<a class="btn gold" id="voc_wa" href="https://wa.me/919843121212" target="_blank" rel="noopener">Request Price</a></div>
<p id="voc_msg" class="vmsg" role="status" aria-live="polite"></p>
<p class="meta" style="margin:8px 0 0">Price = our service fee + 18% GST. We confirm exactly what is required for your trip before we apply.</p></div>"""
        panels += f"""<div class="vpanel" data-c="other" hidden>
<div class="vhead"><div><h3>🌐 Other country</h3><p class="meta">Travelling somewhere not listed above? Type the country – our visa team will send you the exact documents, fee and processing time for it.</p></div></div>
<div class="vother"><label>Which country are you visiting?<input id="vo_country" maxlength="60" autocomplete="off" placeholder="e.g. Kenya, Bhutan, Brazil, South Korea"></label>
<a class="btn gold" id="vo_wa" href="https://wa.me/919843121212" target="_blank" rel="noopener">Request checklist &amp; price</a></div>
<p id="vo_msg" class="vmsg" role="status" aria-live="polite"></p>
<p class="meta" style="margin:8px 0 0">Price = government / embassy fee (no GST) + our service fee + 18% GST on the service fee. Requirements differ by country and visa type – we confirm the final checklist for your case before you apply.</p>
<p><a class="btn outline" href="#upload" id="vo_up">Upload documents for this country</a></p></div>"""
    T = dict(
      crumb="Passport Services" if P else "Visa Services",
      kicker="🛂 Passport services" if P else "🛂 Visa services",
      h1="Passport Services" if P else "Visa Services",
      intro=("New passport, renewal, minor, Tatkaal or lost passport – check the documents required, request the price, and upload your documents securely. We fill the forms and book your Passport Seva Kendra appointment." if P else
             "Check the documents required for your visa, request the price, and upload your documents securely – our visa team will review them and call you back."),
      k2="Choose your service" if P else "Visas & arrival cards",
      h2="Documents required by service" if P else "Visas & Digital Arrival Cards",
      lead2=("Select a service to see the checklist and the current government fee (as revised by the Ministry of External Affairs from 1 July 2026). Tap <b>Apply now</b> to upload your documents and pay online." if P else
             "Pick a country to see the documents required, when to apply and whether biometrics are needed, then tap <b>Request Price</b>. Need a <b>multiple-entry</b> or <b>express</b> visa? Choose it in the form below. Suggested times allow for weekends and public holidays in India and the destination country – apply earlier around festivals and peak season."),
      h3="Upload your passport documents" if P else "Upload your visa documents",
      team="passport team" if P else "visa team",
      sel_label="Service*" if P else "Country*",
      type_row=('<input type="hidden" name="visa_type" value="Passport">' if P else
                '<label>Visa type<select name="visa_type"><option>Tourist</option><option>Business</option><option>Visiting family / friends</option><option>Student</option><option>Transit</option></select></label>'),
      date_label="Needed by (travel date, if any)" if P else "Travel date",
      trav_label="Number of applicants" if P else "Number of travellers",
      files_hint="(select multiple files – address proof, birth proof, old passport…)" if P else "(select multiple files – passport, photo, bank statements, ITR, bookings…)",
      notes_ph="e.g. change of name or address, urgent travel" if P else "Anything we should know – e.g. previous visa refusals, travelling with children",
      consent="to process my passport application" if P else "to process my visa application",
      payfor="passport service fees" if P else "visa fees",
    )
    if P:
        form_html = f"""<form id="vform" class="vform" novalidate>
<div class="row"><label>Full name*<input name="full_name" required maxlength="120" autocomplete="name"></label>
<label>Mobile number*<input name="phone" required inputmode="tel" maxlength="20" autocomplete="tel" placeholder="10-digit mobile, or +country code"></label></div>
<div class="row"><label>Email<input name="email" type="email" maxlength="160" autocomplete="email"></label>
<label>{T["sel_label"]}<select name="country" required>{opts}</select></label></div>
{'' if P else '<label id="ocwrap" hidden>Which country?*<input name="other_country" maxlength="60" autocomplete="off" placeholder="e.g. Kenya, Bhutan, South Korea"></label>'}
{other_list}
<div class="row">{T["type_row"]}
<label>{T["date_label"]}<input name="travel_date" type="date"></label></div>
<div class="row"><label>{T["trav_label"]}<input name="travellers" type="number" min="1" max="50" value="1"></label><label>Preferred Passport Seva Kendra<input name="psk" maxlength="60" list="psklist" placeholder="e.g. nearest PSK – or leave blank" autocomplete="off"></label></div>
<datalist id="psklist"><option value="Nearest Passport Seva Kendra (PSK)"><option value="Nearest Post Office PSK (POPSK)"><option value="Not sure – please suggest the nearest"></datalist>
<div class="row"><label class="pexp" hidden>Current passport expiry date<input name="old_expiry" type="date"></label><label>Has your address changed since your last passport?<select name="addr_change"><option value="">Not applicable / first passport</option><option>No</option><option>Yes</option><option>Not sure</option></select></label></div>
<div id="pchk" class="pchk" hidden></div>
<label class="chk"><input type="checkbox" name="later"><span>I don't have my documents ready – <b>I'll send them later</b> (we'll call you with the checklist).</span></label>
<label class="pfiles">Documents* <small>{T["files_hint"]}</small>
<input name="files" type="file" multiple required accept=".pdf,.jpg,.jpeg,.png,.heic,.heif,.webp,application/pdf,image/*"></label>
<div id="flist" class="flist"></div>
<label>Notes for our team<textarea name="notes" maxlength="1500" rows="3" placeholder="{T["notes_ph"]}"></textarea></label>
<label class="chk"><input type="checkbox" name="consent" required><span>I agree that The Real Tours and Travels may use these documents only {T["consent"]}, as per the <a href="../privacy-policy/">Privacy Policy</a>.</span></label>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn gold" type="submit" id="vsubmit">Upload documents securely</button>
<p id="vmsg" class="vmsg" role="status" aria-live="polite"></p>
</form>"""
        pdocs = json.dumps({n: docs for (_, _, n, _, docs) in ITEMS}, ensure_ascii=False)
        form_js = f"""const f=document.getElementById('vform'),msg=document.getElementById('vmsg'),btn=document.getElementById('vsubmit'),fl=document.getElementById('flist');
const PDOCS={pdocs};const pchk=document.getElementById('pchk'),pexp=f.querySelector('.pexp'),pfiles=f.querySelector('.pfiles');
function syncP(){{const sv=f.country.value,L=PDOCS[sv]||[];pchk.innerHTML=L.length?'<b>Documents needed for '+sv+':</b><ul class="ticks">'+L.map(x=>'<li>'+x+'</li>').join('')+'</ul>':'';pchk.hidden=!L.length;pexp.hidden=/^Fresh/i.test(sv)||/minor/i.test(sv);
document.querySelectorAll('.vtab').forEach(b=>{{if(b.textContent.trim().endsWith(sv))b.click();}});}}
f.country.addEventListener('change',syncP);syncP();
f.later.addEventListener('change',()=>{{pfiles.hidden=f.later.checked;f.files.required=!f.later.checked;}});
f.files.addEventListener('change',()=>{{fl.innerHTML=[...f.files.files].map(x=>'<span>📄 '+x.name.replace(/[<>&]/g,'')+' · '+(x.size/1048576).toFixed(1)+' MB</span>').join('');}});
function uuid(){{return (crypto.randomUUID?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,c=>{{const r=Math.random()*16|0;return (c=='x'?r:(r&3|8)).toString(16);}}));}}
function safe(n){{return n.normalize('NFKD').replace(/[^A-Za-z0-9._-]+/g,'_').slice(-80)||'file';}}
f.addEventListener('submit',async e=>{{
 e.preventDefault();msg.className='vmsg';
 if(f.company_website.value){{msg.textContent='✅ Thank you – documents received.';msg.classList.add('ok');return;}} // spam trap
 const d=new FormData(f),files=[...f.files.files];
 const phone=(d.get('phone')||'').replace(/[^0-9+]/g,'');
 if(!d.get('full_name').trim()||phone.length<10){{msg.textContent='Please enter your name and a valid mobile number.';msg.classList.add('err');return;}}
 const later=f.later.checked;
 if(!later&&!files.length){{msg.textContent='Please choose at least one document to upload – or tick "I\\'ll send them later".';msg.classList.add('err');return;}}
 if(files.length>25){{msg.textContent='Please upload up to 25 files at a time.';msg.classList.add('err');return;}}
 const big=files.find(x=>x.size>10485760);if(big){{msg.textContent=big.name+' is larger than 10 MB. Please upload a smaller scan.';msg.classList.add('err');return;}}
 let country=d.get('country');
 if(country==='Other'){{country=(d.get('other_country')||'').trim();if(country.length<2){{msg.textContent='Please type the country you are visiting.';msg.classList.add('err');f.other_country.focus();return;}}}}
 if(!d.get('consent')){{msg.textContent='Please tick the consent box.';msg.classList.add('err');return;}}
 btn.disabled=true;const id=uuid(),paths=[];
 try{{
  for(let i=0;i<files.length;i++){{
   msg.textContent='Uploading '+(i+1)+' of '+files.length+'…';
   const p='applications/'+id+'/'+String(i+1).padStart(2,'0')+'-'+safe(files[i].name);
   const r=await fetch(SB+'/storage/v1/object/visa-documents/'+p,{{method:'POST',headers:{{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':files[i].type||'application/octet-stream','x-upsert':'false'}},body:files[i]}});
   if(!r.ok)throw new Error('upload '+r.status);
   paths.push(p);
  }}
  const px=[(d.get('psk')||'').trim()?'Preferred PSK: '+d.get('psk').trim():'',d.get('old_expiry')?'Current passport expires: '+d.get('old_expiry'):'',d.get('addr_change')?'Address changed since last passport: '+d.get('addr_change'):'',later?'Documents: will send later':''].filter(Boolean);
  const row={{id,full_name:d.get('full_name').trim(),phone,email:(d.get('email')||'').trim()||null,country:country.slice(0,60),visa_type:d.get('visa_type'),travel_date:d.get('travel_date')||null,travellers:parseInt(d.get('travellers'))||null,notes:[...px,(d.get('notes')||'').trim()].filter(Boolean).join(' | ').slice(0,2000)||null,files:paths}};
  const r2=await fetch(SB+'/rest/v1/visa_applications',{{method:'POST',headers:{{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':'application/json',Prefer:'return=minimal'}},body:JSON.stringify(row)}});
  if(!r2.ok)throw new Error('save '+r2.status);
  notify('New {"passport" if P else "visa"} documents '+id.slice(0,8).toUpperCase()+' – '+row.full_name,'Name: '+row.full_name+'\\nPhone: '+row.phone+(row.email?'\\nEmail: '+row.email:'')+'\\n{"Service" if P else "Country"}: '+row.country+'\\nType: '+row.visa_type+(row.travel_date?'\\nTravel date: '+row.travel_date:'')+'\\nApplicants: '+(row.travellers||1)+'\\nFiles uploaded: '+paths.length+' (see Supabase → Storage → visa-documents → applications/'+id+')'+(row.notes?'\\nNotes: '+row.notes:''),row.email||'');
  if(window.rttPass)window.rttPass.lock(id.slice(0,8).toUpperCase());
  f.reset();fl.innerHTML='';syncOther();if(typeof syncP==='function'){{syncP();pfiles.hidden=false;f.files.required=true;}}
  msg.innerHTML='✅ Thank you! '+(paths.length?'Your documents were uploaded securely':'Your request is saved')+' (reference: <b>'+id.slice(0,8).toUpperCase()+'</b>). Our team will call you shortly. For faster service, <a href="https://wa.me/919843121212?text='+encodeURIComponent('Hi, I uploaded my documents on your website. Reference: '+id.slice(0,8).toUpperCase())+'" target="_blank" rel="noopener">WhatsApp us your reference</a>.';
  msg.classList.add('ok');setTimeout(()=>{{const pn=document.querySelector('#pay #ptot');if(pn)pn.scrollIntoView({{behavior:'smooth',block:'end'}});}},900);
 }}catch(err){{msg.textContent='Sorry, the upload did not complete. Please try again, or WhatsApp your documents to 98431 21212.';msg.classList.add('err');}}
 btn.disabled=false;
}});"""
    else:
        form_html = VISA_FORM_NEW.replace("__OPTS__", opts).replace("__OTHERLIST__", other_list)
        form_js = (VISA_JS_NEW.replace("__DOCS__", json.dumps({n: clean_docs(docs) for (_, _, n, _, docs) in ITEMS}, ensure_ascii=False))
                   .replace("__CENTRE__", json.dumps([n for (c, _, n, _, _) in ITEMS if c in VISA_CENTRE_CODES])))
    return f"""
<section class="hero"><div class="wrap"><div><div class="crumbs"><a href="../">Home</a> › {T["crumb"]}</div>
<span class="kicker">{T["kicker"]}</span>
<h1>{T["h1"]}</h1>
<p>{T["intro"]}</p>

</div>{seal("../")}</div></section>
{"" if P else visa_finder(ITEMS) + VF_PARAM_JS + MY_BANNER + vguides(ITEMS)}
<section id="countries"{"" if P else ' style="padding-top:0"'}><div class="wrap">
{f"""<div class="head"><span class="kicker">{T["k2"]}</span><h2>{T["h2"]}</h2><p class="lead">{T["lead2"]}</p></div>
<form class="vfind pfind" id="pfind" onsubmit="return false"><label><span>Select passport service</span><select id="pf_s"><option value="">Select service</option>{"".join(f'<option value="{c}">{n}</option>' for (c,_,n,_,_) in ITEMS)}</select></label><button class="btn gold" id="pf_go" type="submit">Show details</button></form>
<p class="vmsg" id="pf_msg" role="status"></p>
<div class="vtabs" role="tablist" hidden>{tabs}</div>
<div class="vbox" id="pf_box" hidden>{panels}</div>
<script>(function(){{const s=document.getElementById('pf_s'),bx=document.getElementById('pf_box'),m=document.getElementById('pf_msg');
function go(){{m.textContent='';m.className='vmsg';if(!s.value){{m.textContent='Please select a passport service.';m.classList.add('err');s.focus();return;}}bx.hidden=false;bx.querySelectorAll('.vpanel').forEach(p=>p.hidden=p.dataset.c!==s.value);setTimeout(()=>bx.scrollIntoView({{behavior:'smooth',block:'start'}}),30);}}
s.addEventListener('change',()=>{{if(s.value)go();}});document.getElementById('pfind').addEventListener('submit',go);}})();</script>""" if P else ""}
<div class="vtrack" id="track"><div><b>🔎 Already applied with us? Track your application</b><p>Enter the reference number from your confirmation – we reply on WhatsApp with the latest status.</p></div>
<div class="vtrk"><input id="trk_ref" maxlength="20" placeholder="Reference, e.g. 3F9A1C2B" autocomplete="off" aria-label="Your reference number"><a class="btn gold" id="trk_go" href="https://wa.me/919843121212" target="_blank" rel="noopener">Track on WhatsApp</a></div>
<p class="vmsg" id="trk_msg" role="status" aria-live="polite"></p></div>
{PREMIND if P else ""}
</div></section>

<section class="alt" id="upload" hidden><div class="wrap" style="max-width:820px">
<div class="head"><span class="kicker">Secure upload</span><h2>{T["h3"]}</h2><p class="lead">Upload clear scans or photos (PDF, JPG or PNG, up to 10 MB each). Your documents are stored privately and seen only by our {T["team"]}.</p></div>
{form_html}
<div class="paybox" id="pay"><span class="kicker" style="justify-content:center">Secure payment</span><h3 style="font-size:26px;margin:4px 0 8px">Pay {T["payfor"]} online</h3>
<div class="gcalc vmode" id="gcalc">
<div class="grow"><label>Government / embassy fee <small>(as confirmed by us – no GST)</small><span class="gin">₹<input type="number" min="0" step="1" inputmode="decimal" id="g_gov" placeholder="0"></span></label>
<label>Our service fee <small>(as confirmed by us)</small><span class="gin">₹<input type="number" min="0" step="1" inputmode="decimal" id="g_fee" placeholder="0"></span></label></div>
<label class="chk gb2b"><input type="checkbox" id="g_b2b"><span>I need a <b>GST invoice</b> for my business (enter your GSTIN)</span></label>
<div class="grow" id="g_bizrow" hidden><label>Client GSTIN<span class="gin"><input id="g_gstin" maxlength="15" placeholder="e.g. 27ABCDE1234F1Z5" style="text-transform:uppercase;letter-spacing:1px" autocomplete="off"></span><small id="g_gmsg"></small></label>
<label>Company / business name<span class="gin"><input id="g_co" maxlength="120" placeholder="As per GST registration"></span></label></div>
<label class="gst8">Your state / UT <select id="g_state">{GST_STATE_OPTS}</select></label>
<p class="gout" id="g_out" hidden>🌍 <b>Clients outside India:</b> GST on our service fee can be different when you live abroad. The total below is an estimate – our team will confirm the exact amount before you pay, so please message us first.</p>
<table class="gtab"><tr><td>Government / embassy fee (pure agent, no GST)</td><td id="o_gov">₹0.00</td></tr>
<tr><td>Service fee (SAC 9985)</td><td id="o_fee">₹0.00</td></tr>
<tr id="r_c"><td>CGST @ 9%</td><td id="o_c">₹0.00</td></tr><tr id="r_s"><td>SGST @ 9%</td><td id="o_s">₹0.00</td></tr><tr id="r_i" hidden><td>IGST @ 18%</td><td id="o_i">₹0.00</td></tr>
<tr class="gtot"><td>Total to pay</td><td id="o_t">₹0.00</td></tr></table>
<p class="gnote"><span id="g_hint" hidden></span>A GST tax invoice (our GSTIN 27AMUPK4723E1ZU) will be issued for the service fee<span id="g_to"></span>.</p></div>
{PASS_PTOT if P else VISA_PTOT}
</div>
{"" if P else GROUP_BOX}
<p class="meta" style="text-align:center;margin-top:16px">Prefer WhatsApp or visiting us? Call/WhatsApp <a href="tel:{PHONE_RAW}">{PHONE}</a> or visit our office.</p>
</div></section>
{cta_band()}
{PASS_PAY_JS.replace("__RATES__", json.dumps({c: RATES[c] for (c,_,_,_,_) in ITEMS if RATES.get(c)})).replace("__NAMES__", json.dumps({c:n for (c,_,n,_,_) in ITEMS})) if P else VISA_PAY_JS}
<script>
(function(){{
const SB="{SB_URL}",KEY="{SB_KEY}";
const notify=(s,t,r)=>{{try{{fetch('https://formsubmit.co/ajax/enquiry@therealtoursandtravels.com',{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify((()=>{{const o={{_subject:s,message:t,_replyto:r||'',_template:'table',_captcha:'false',source:location.href}};const m=(s.match(/(\\S+) – /)||[])[1]||'';const ref=/^[A-Z0-9-]{{6,}}$/.test(m)?m:'';if(r&&/@/.test(r)&&ref){{o.email=r;o._autoresponse='Thank you for contacting The Real Tours and Travels. We have received your request (reference '+ref+') and our team will get back to you shortly. Please quote this reference in any message to us. For anything urgent, call or WhatsApp +91 98431 21212. – The Real Tours and Travels · www.therealtoursandtravels.com';}}return o;}})())}}).catch(()=>{{}});}}catch(_){{}}}};
(function(){{const $=i=>document.getElementById(i),inr=n=>'₹'+n.toLocaleString('en-IN',{{minimumFractionDigits:2,maximumFractionDigits:2}}),r2=n=>Math.round(n*100)/100;
function calc(){{const g=Math.max(0,+$('g_gov').value||0),f=Math.max(0,+$('g_fee').value||0),inS=$('g_state').value==='27';$('g_out').hidden=$('g_state').value!=='OUT';const c=r2(f*.09),i=r2(f*.18);
$('o_gov').textContent=inr(g);$('o_fee').textContent=inr(f);$('o_c').textContent=$('o_s').textContent=inr(c);$('o_i').textContent=inr(i);
$('r_c').hidden=$('r_s').hidden=!inS;$('r_i').hidden=inS;$('o_t').textContent=inr(r2(g+f+(inS?2*c:i)));}}
const GST_RE=/^[0-3][0-9][A-Z]{{5}}[0-9]{{4}}[A-Z][1-9A-Z]Z[0-9A-Z]$/;
function biz(){{if(!$('g_b2b')){{calc();return;}}const on=$('g_b2b').checked;$('g_bizrow').hidden=!on;const g=$('g_gstin').value.toUpperCase().replace(/\\s/g,'');$('g_gstin').value=g;
 let ok=false;if(on&&g){{ok=GST_RE.test(g);$('g_gmsg').textContent=ok?'✓ Valid format · State code '+g.slice(0,2)+(g.slice(0,2)==='27'?' (Maharashtra – CGST + SGST)':' (outside Maharashtra – IGST)'):'Please check – GSTIN has 15 characters, e.g. 27ABCDE1234F1Z5';$('g_gmsg').style.color=ok?'#17703a':'var(--crimson)';if(ok){{const sc={{'25':'26','28':'37'}}[g.slice(0,2)]||g.slice(0,2);if($('g_state').querySelector('option[value="'+sc+'"]')){{$('g_state').value=sc;$('g_state').disabled=true;}}}}}}
 if(!ok){{$('g_state').disabled=false;if(!g)$('g_gmsg').textContent='';}}
 const stN=$('g_state').options[$('g_state').selectedIndex].text;$('g_hint').textContent=on&&ok?', and enter '+g+' in the “Client GSTIN” box (company name in “Tour or Booking Details”)':($('g_state').value==='OUT'?' – please mention the country you live in under “Tour or Booking Details”, and pay only after our team confirms the amount':' – please also mention your state (“'+stN+'”) in “Tour or Booking Details” so we can show it on your invoice');
 $('g_to').textContent=on&&ok?' in the name of '+($('g_co').value.trim()||'your business')+', GSTIN '+g:'';calc();}}
['g_gov','g_fee'].forEach(x=>$(x)&&$(x).addEventListener('input',calc));if($('g_state'))$('g_state').addEventListener('change',biz);['g_b2b','g_gstin','g_co'].forEach(x=>$(x)&&$(x).addEventListener('input',biz));if($('g_b2b'))$('g_b2b').addEventListener('change',biz);if($('g_gov'))biz();}})();
const tabs=document.querySelectorAll('.vtab'),panels=document.querySelectorAll('.vpanel');
function show(c){{tabs.forEach(t=>t.classList.toggle('on',t.dataset.c===c));panels.forEach(p=>p.hidden=p.dataset.c!==c);}}
tabs.forEach(t=>t.addEventListener('click',()=>show(t.dataset.c)));
const names={json.dumps({c:n for (c,_,n,_,_) in ITEMS})};
const csel=document.querySelector('select[name=country]'),ocw=document.getElementById('ocwrap');
const syncOther=()=>{{if(ocw)ocw.hidden=csel.value!=='Other';}};csel.addEventListener('change',syncOther);
document.querySelectorAll('[data-pick]').forEach(a=>a.addEventListener('click',()=>{{csel.value=names[a.dataset.pick];csel.dispatchEvent(new Event('change'));}}));
const vo=document.getElementById('vo_country');
if(vo){{
 const vmsg=document.getElementById('vo_msg');
 document.getElementById('vo_wa').addEventListener('click',e=>{{const c=vo.value.trim();vmsg.className='vmsg';vmsg.textContent='';
  if(c.length<2){{e.preventDefault();vmsg.textContent='Please type the country you are visiting.';vmsg.classList.add('err');vo.focus();return;}}
  e.currentTarget.href='https://wa.me/919843121212?text='+encodeURIComponent('Hi The Real Tours and Travels, please share the documents required and the price for a '+c+' visa. Travellers:  Travel date: ');}});
 document.getElementById('vo_up').addEventListener('click',()=>{{csel.value='Other';const c=vo.value.trim();if(c)f.other_country.value=c;csel.dispatchEvent(new Event('change'));}});
}}
const trk=document.getElementById('trk_ref');
if(trk){{const tm=document.getElementById('trk_msg');document.getElementById('trk_go').addEventListener('click',e=>{{const r=trk.value.trim().toUpperCase();tm.className='vmsg';tm.textContent='';
 if(!/^[A-Z0-9-]{{6,20}}$/.test(r)){{e.preventDefault();tm.textContent='Please enter the reference number from your confirmation (letters and numbers).';tm.classList.add('err');trk.focus();return;}}
 e.currentTarget.href='https://wa.me/919843121212?text='+encodeURIComponent('Hi The Real Tours and Travels, please update me on the status of my {"passport" if P else "visa"} application. Reference: '+r);}});}}
const prm=document.getElementById('premind');
if(prm){{const pm=prm.querySelector('.vmsg');prm.addEventListener('submit',async e=>{{e.preventDefault();pm.className='vmsg';
 if(prm.company_website.value){{pm.textContent='✅ Done.';pm.classList.add('ok');return;}}
 const nm=prm.rname.value.trim(),c=prm.rphone.value.trim(),dg=c.replace(/[^0-9]/g,''),ex=prm.rexp.value;
 const okP=c.startsWith('+')?dg.length>=8&&dg.length<=15:dg.length>=10&&dg.length<=13;
 if(!okP){{pm.textContent='Please enter a valid mobile number.';pm.classList.add('err');return;}}
 if(!ex){{pm.textContent='Please choose your passport expiry date.';pm.classList.add('err');return;}}
 const rd=new Date(ex+'T00:00');rd.setMonth(rd.getMonth()-9);const rdt=rd.toLocaleDateString('en-IN',{{month:'long',year:'numeric'}});
 const id=(crypto.randomUUID?crypto.randomUUID():String(Date.now())),ref='PR-'+id.replace(/-/g,'').slice(0,6).toUpperCase();
 try{{const r=await fetch(SB+'/rest/v1/service_enquiries',{{method:'POST',headers:{{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':'application/json',Prefer:'return=minimal'}},body:JSON.stringify({{id:crypto.randomUUID?id:undefined,service:'Passport expiry reminder',travel_month:ex,full_name:nm||null,phone:c.replace(/[^0-9+]/g,'').slice(0,20),notes:'Passport expires '+ex+'. Remind around '+rdt+'.'}})}});if(!r.ok)throw 0;}}
 catch(_){{pm.textContent='Sorry, something went wrong. Please WhatsApp us on 98431 21212.';pm.classList.add('err');return;}}
 notify('New passport reminder '+ref+' – '+(nm||c),'Name: '+(nm||'')+'\\nMobile: '+c+'\\nPassport expires: '+ex+'\\nSend renewal reminder around: '+rdt,'');
 pm.innerHTML='✅ Done! We will remind you around <b>'+rdt+'</b> (ref '+ref+').';pm.classList.add('ok');prm.reset();}});}}
const voc=document.getElementById('voc_country');
if(voc){{
 const m=document.getElementById('voc_msg');
 document.getElementById('voc_wa').addEventListener('click',e=>{{const c=voc.value.trim();m.className='vmsg';m.textContent='';
  if(c.length<2){{e.preventDefault();m.textContent='Please type the country you are visiting.';m.classList.add('err');voc.focus();return;}}
  e.currentTarget.href='https://wa.me/919843121212?text='+encodeURIComponent('Hi The Real Tours and Travels, please help me with the arrival card / travel permit for '+c+' and share the price. Travellers:  Travel date: ');}});
}}
{form_js}
}})();
</script>"""

# New visa upload form (visa page only). Plain/raw strings – tokens __X__ are filled in by visa_page().
VISA_FORM_NEW = r"""<form id="vform" class="vform" novalidate>
<div class="row"><label>Full name* <small>(main contact)</small><input name="full_name" required maxlength="120" autocomplete="name"></label>
<label>Mobile number*<input name="phone" required inputmode="tel" maxlength="20" autocomplete="tel" placeholder="10-digit mobile, or +country code"></label></div>
<div class="row"><label>Email<input name="email" type="email" maxlength="160" autocomplete="email"></label>
<label>Passport nationality*<select name="nationality"><option>Indian</option><option value="Other">Other – type below</option></select></label></div>
<label id="natwrap" hidden>Which nationality?*<input name="nationality_other" maxlength="40" autocomplete="off" placeholder="e.g. British, American, Canadian (OCI card holders too)"></label>
<div class="row"><label>Country*<select name="country" required>__OPTS__</select></label>
<label>Visa type<select name="visa_type"><option>Tourist</option><option>Business</option><option>Visiting family / friends</option><option>Student</option><option>Transit</option><option>Medical</option><option>Conference / Event</option><option>Work / Employment</option><option>Pilgrimage (e.g. Umrah)</option><option>Not sure – please advise</option></select></label></div>
<div id="voptw" hidden><label>Visa option*<select name="visa_option" id="vopt"></select></label><p class="vqline" id="vqline"></p></div>
<div class="row"><label>Entries needed<select name="entries"><option>Single entry</option><option>Multiple entry</option></select></label><label>Processing<select name="speed"><option>Standard</option><option>Express (where available)</option></select></label><span class="vnote">Multiple-entry visas are issued at the embassy's discretion and often depend on your travel history – we advise what you can apply for.</span></div>
<label id="ocwrap" hidden>Which country?*<input name="other_country" maxlength="60" autocomplete="off" placeholder="e.g. Kenya, Bhutan, South Korea"></label>
__OTHERLIST__
<div class="row"><label>Travel date<input name="travel_date" type="date"></label>
<label>Return date<input name="return_date" type="date"></label></div>
<div class="row"><label>Employment status<select name="employment"><option value="">Select…</option><option>Salaried</option><option>Self-employed / Business owner</option><option>Student</option><option>Retired</option><option>Homemaker</option><option>Other</option></select></label>
<label id="empow" hidden>Your occupation<input name="employment_other" maxlength="60" placeholder="e.g. freelancer, farmer, NRI, between jobs"></label></div>
<div id="apptwrap" class="appt" hidden><label>Your city or town <small>(for the visa-centre appointment)</small><input name="appt_city" maxlength="60" autocomplete="address-level2" placeholder="e.g. Delhi, Ahmedabad, Bengaluru, Pune"></label>
<p class="vnote" id="apptnote"></p></div>
<div class="row"><fieldset class="yn"><legend>Ever been refused a visa for any country?</legend><div class="chips"><label><input type="radio" name="refused" value="No" checked>No</label><label><input type="radio" name="refused" value="Yes">Yes</label></div></fieldset>
<fieldset class="yn"><legend>Visited the US, UK, Schengen, Canada or Australia in the last 5 years?</legend><div class="chips"><label><input type="radio" name="history" value="No" checked>No</label><label><input type="radio" name="history" value="Yes">Yes</label></div></fieldset></div>
<p id="refnote" class="vnote" hidden>Please mention the country and year of the refusal in the notes below – it helps us prepare a stronger application.</p>
<div class="row"><label>Number of travellers<input name="travellers" type="number" min="1" max="10" value="1"></label><span class="vnote">Applying for 10 or more people? See <a href="#vgroup">group visa applications</a> below.</span></div>
<div id="vcheck" class="vcheck" hidden></div>
<label class="chk"><input type="checkbox" name="later"><span>I'll send my documents later – just save my details for now</span></label>
<p class="vnote famnote" id="famnote" hidden>👨‍👩‍👧‍👦 <b>Family or group trip?</b> Upload each person's passport and photo under their own name. Shared documents – bank statements, ITR, flight and hotel bookings – only need to be uploaded once, under the person paying for the trip. Scanned everyone into one file? Upload it under Traveller 1 and tick the box for the others.</p>
<div id="tlist" class="tlist"></div>
<label>Notes for our team<textarea name="notes" maxlength="1000" rows="3" placeholder="Anything we should know – e.g. details of a previous refusal, travelling with children, urgent travel"></textarea></label>
<label class="chk"><input type="checkbox" name="consent" required><span>I agree that The Real Tours and Travels may use my details and documents only to process my visa application, as per the <a href="../privacy-policy/">Privacy Policy</a>.</span></label>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn gold" type="submit" id="vsubmit">Upload documents securely</button>
<p id="vmsg" class="vmsg" role="status" aria-live="polite"></p>
</form>"""

VISA_JS_NEW = r"""const f=document.getElementById('vform'),msg=document.getElementById('vmsg'),btn=document.getElementById('vsubmit');
const DOCS=__DOCS__;
const EMP={"Salaried":["Last 3 months' salary slips","Leave / NOC letter from your employer","Income tax returns (ITR) for the last 2–3 years","Bank statements for the last 6 months"],
"Self-employed / Business owner":["Business proof – GST certificate, Shop Act licence or company registration","Income tax returns (ITR) for the last 3 years","Personal and business bank statements for the last 6 months","Cover letter on your business letterhead"],
"Student":["College ID card and bonafide / enrolment letter","NOC / leave letter from your college","Parents' bank statements and ITR, with a sponsorship letter"],
"Retired":["Retirement letter or pension proof","Bank statements for the last 6 months","Income tax returns (ITR), if filed"],
"Homemaker":["Spouse's bank statements and ITR","Sponsorship letter from your spouse","Marriage certificate (if asked for)"],
"Other":["Proof of income – recent bank statements, and ITR if you file one","If someone else is paying for the trip: their bank statements, ITR and a sponsorship letter"]};
const CENTRE=__CENTRE__; // countries whose visa needs a visit to a visa centre / consulate
const REL=['Self (main contact)','Spouse','Child (under 18)','Child (18 or older)','Parent','Sibling','Other relative','Friend / colleague'];
const ACCEPT='.pdf,.jpg,.jpeg,.png,.heic,.heif,.webp,application/pdf,image/*';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const today=new Date(Date.now()+330*60000).toISOString().slice(0,10);
f.travel_date.min=today;f.return_date.min=today;
const addMonths=(ds,m)=>{const d=new Date(ds+'T00:00');d.setMonth(d.getMonth()+m);return d.toISOString().slice(0,10);};
const nice=ds=>new Date(ds+'T00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'});
// ---- nationality / refusal note ----
const natw=document.getElementById('natwrap');f.nationality.addEventListener('change',()=>{natw.hidden=f.nationality.value!=='Other';});
f.querySelectorAll('input[name=refused]').forEach(r=>r.addEventListener('change',()=>{document.getElementById('refnote').hidden=f.querySelector('input[name=refused]:checked').value!=='Yes';}));
// ---- checklist for the chosen country (+ employment) ----
const vcheck=document.getElementById('vcheck');
function countryName(){return csel.value==='Other'?(f.other_country.value.trim()||'your destination'):csel.value;}
function drawCheck(){const c=csel.value,emp=f.employment.value;if(!c){vcheck.hidden=true;return;}
 let h='<h4>📋 Documents checklist – '+esc(countryName())+'</h4>';
 if(DOCS[c])h+='<ul>'+DOCS[c].map(x=>'<li>'+x+'</li>').join('')+'</ul>';
 else h+='<p>Our visa team will share the exact checklist for '+esc(countryName())+'. Usually needed: passport (front &amp; back), a recent photo with white background, bank statements, ITR and your flight / hotel bookings.</p>';
 if(EMP[emp])h+='<h4>Also needed – '+esc(emp==='Other'?(f.employment_other.value.trim()||'your occupation'):emp)+'</h4><ul>'+EMP[emp].map(x=>'<li>'+x+'</li>').join('')+'</ul>';
 h+='<p class="vnote">Upload what you have – our team will tell you if anything else is needed for your case.</p>';
 vcheck.innerHTML=h;vcheck.hidden=false;}
csel.addEventListener('change',drawCheck);f.employment.addEventListener('change',drawCheck);f.other_country.addEventListener('input',drawCheck);
// ---- employment "Other": ask what they do ----
const empow=document.getElementById('empow');f.employment.addEventListener('change',()=>{empow.hidden=f.employment.value!=='Other';});f.employment_other.addEventListener('input',drawCheck);
// ---- visa-centre city: only asked when the visa needs a visit (or the country is not listed) ----
const apptw=document.getElementById('apptwrap'),apptn=document.getElementById('apptnote');
function syncAppt(){const c=csel.value,need=CENTRE.includes(c),oth=c==='Other';apptw.hidden=!(need||oth);
 apptn.textContent=need&&c==='Australia'?'Australia may ask applicants in India to give fingerprints and a photo at a visa centre. Tell us where you live – if it is needed, we\'ll book the nearest centre for you.':need?c+' visas need a visit to a visa centre'+(c==='United States'?' and an interview at the US consulate':' for fingerprints and a photo')+'. Tell us where you live – we\'ll book your appointment at the nearest centre and tell you exactly where to go and what to carry.'
  :'If '+countryName()+' needs a visa-centre visit, we\'ll book it at the centre nearest to you. Many countries are online-only – we\'ll let you know.';}
csel.addEventListener('change',syncAppt);f.other_country.addEventListener('input',syncAppt);
// ---- one block per traveller: name, passport expiry, documents ----
const tlist=document.getElementById('tlist');
function block(i){const b=document.createElement('div');b.className='tblock';
 b.innerHTML='<h4>Traveller '+(i+1)+'</h4><div class="row"><label>Name as on passport'+(i?'*':' <small>(if different from main contact)</small>')+'<input data-tn maxlength="80" autocomplete="off"></label>'+
 '<label>Relationship to main contact<select data-tr>'+(i?'<option value="">Select…</option>':'')+REL.map(r=>'<option>'+r+'</option>').join('')+'</select></label></div>'+
 '<div class="row"><label>Passport expiry date<input data-tx type="date"></label><span></span></div><p class="pwarn" hidden></p>'+
 '<p class="tminor" hidden></p>'+
 (i?'<label class="chk tsame"><input type="checkbox" data-ts><span>This traveller\'s documents are in the same file(s) as Traveller 1</span></label>':'')+
 '<label class="tfiles">Documents for this traveller* <small>(select several files – passport, photo, bank statements, ITR…)</small><input data-tf type="file" multiple accept="'+ACCEPT+'"></label><div class="flist"></div>';
 const fi=b.querySelector('[data-tf]'),fl=b.querySelector('.flist'),tr=b.querySelector('[data-tr]'),tm=b.querySelector('.tminor'),ts=b.querySelector('[data-ts]');
 fi.addEventListener('change',()=>{fl.innerHTML=[...fi.files].map(x=>{const big=x.size>10485760,shr=/^image\/(jpeg|png|webp)$/.test(x.type)&&x.size>3145728;
  return '<span>📄 '+esc(x.name)+' · '+(x.size/1048576).toFixed(1)+' MB'+(shr?' – will be resized':big?' – too large (max 10 MB)':'')+'</span>';}).join('');});
 tr.addEventListener('change',()=>{tm.hidden=tr.value!=='Child (under 18)';tm.innerHTML='<b>For children under 18, usually also needed:</b> birth certificate · copies of both parents\' passports · if travelling with only one parent, a consent (NOC) letter from the other parent. We confirm the exact list for '+esc(countryName())+'.';});
 if(ts)ts.addEventListener('change',()=>syncFiles(b));
 b.querySelector('[data-tx]').addEventListener('change',checkPassports);return b;}
function drawTravellers(){const n=Math.min(10,Math.max(1,parseInt(f.travellers.value)||1));
 while(tlist.children.length<n)tlist.appendChild(block(tlist.children.length));
 while(tlist.children.length>n)tlist.lastElementChild.remove();
 syncLater();checkPassports();}
f.travellers.addEventListener('input',drawTravellers);
// ---- send documents later ----
function syncFiles(b){const later=f.later.checked,ts=b.querySelector('[data-ts]'),same=!!(ts&&ts.checked);b.querySelectorAll('.tfiles,.flist').forEach(x=>x.hidden=later||same);if(ts)ts.closest('label').hidden=later;}
function syncLater(){const later=f.later.checked;tlist.querySelectorAll('.tblock').forEach(syncFiles);document.getElementById('famnote').hidden=later||tlist.children.length<2;btn.textContent=later?'Save my details':'Upload documents securely';}
f.later.addEventListener('change',syncLater);
// ---- passport validity: most countries need 6 months beyond the return date ----
function checkPassports(){const trav=f.travel_date.value,ret=f.return_date.value||trav;
 tlist.querySelectorAll('.tblock').forEach(b=>{const x=b.querySelector('[data-tx]').value,w=b.querySelector('.pwarn');b.dataset.warn='';
  if(!x){w.hidden=true;return;}
  let t='';
  if(x<=today)t='⚠️ This passport has already expired – it must be renewed before you apply.';
  else if(trav&&x<=trav)t='⚠️ This passport expires before your trip – it must be renewed before you apply.';
  else if(ret&&x<addMonths(ret,6))t='⚠️ This passport expires on '+nice(x)+', less than 6 months after your return date. Most countries need 6 months\' validity – please renew it first.';
  else if(!ret&&x<addMonths(today,6))t='⚠️ This passport expires within 6 months. Most countries need 6 months\' validity after your return – please check before you apply.';
  if(t){w.innerHTML=t+' <a href="../passport/">We can help you renew it →</a>';w.hidden=false;b.dataset.warn='1';}else w.hidden=true;});}
f.travel_date.addEventListener('change',()=>{f.return_date.min=f.travel_date.value||today;if(f.return_date.value&&f.return_date.value<f.travel_date.value)f.return_date.value='';checkPassports();});
f.return_date.addEventListener('change',checkPassports);
drawTravellers();drawCheck();
// ---- shrink large phone photos before upload (keeps PDFs and HEIC as they are) ----
async function shrink(file){if(!/^image\/(jpeg|png|webp)$/.test(file.type)||file.size<=3145728)return file;
 try{const img=await createImageBitmap(file),k=Math.min(1,2400/Math.max(img.width,img.height)),c=document.createElement('canvas');
  c.width=Math.round(img.width*k);c.height=Math.round(img.height*k);c.getContext('2d').drawImage(img,0,0,c.width,c.height);
  const blob=await new Promise(r=>c.toBlob(r,'image/jpeg',.85));if(!blob||blob.size>=file.size)return file;
  return new File([blob],file.name.replace(/\.[^.]+$/,'')+'.jpg',{type:'image/jpeg'});}catch(_){return file;}}
function uuid(){return (crypto.randomUUID?crypto.randomUUID():'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,c=>{const r=Math.random()*16|0;return (c=='x'?r:(r&3|8)).toString(16);}));}
function safe(n){return n.normalize('NFKD').replace(/[^A-Za-z0-9._-]+/g,'_').slice(-80)||'file';}
f.addEventListener('submit',async e=>{
 e.preventDefault();msg.className='vmsg';
 const fail=(t,el)=>{msg.textContent=t;msg.classList.add('err');if(el)el.focus();};
 if(f.company_website.value){msg.textContent='✅ Thank you – details received.';msg.classList.add('ok');return;} // spam trap
 const d=new FormData(f),later=f.later.checked;
 const phone=(d.get('phone')||'').replace(/[^0-9+]/g,'');
 if(!d.get('full_name').trim()||phone.length<10)return fail('Please enter your name and a valid mobile number.',f.full_name);
 let country=d.get('country');
 if(country==='Other'){country=(d.get('other_country')||'').trim();if(country.length<2)return fail('Please type the country you are visiting.',f.other_country);}
 let nat=d.get('nationality');if(nat==='Other'){nat=(d.get('nationality_other')||'').trim();if(nat.length<2)return fail('Please type your passport nationality.',f.nationality_other);}
 const trav=d.get('travel_date')||'',ret=d.get('return_date')||'';
 if(trav&&trav<today)return fail('The travel date cannot be in the past.',f.travel_date);
 if(ret&&trav&&ret<trav)return fail('The return date must be after the travel date.',f.return_date);
 const blocks=[...tlist.querySelectorAll('.tblock')],T=[];
 for(let i=0;i<blocks.length;i++){const b=blocks[i],nm=b.querySelector('[data-tn]').value.trim();
  if(i&&nm.length<2)return fail('Please enter the name of traveller '+(i+1)+' as on their passport.',b.querySelector('[data-tn]'));
  const ts=b.querySelector('[data-ts]'),same=!!(ts&&ts.checked),files=same?[]:[...b.querySelector('[data-tf]').files];
  if(!later&&!same&&!files.length)return fail('Please choose the documents for traveller '+(i+1)+' – or tick "I\'ll send my documents later".',b.querySelector('[data-tf]'));
  T.push({name:nm||d.get('full_name').trim(),rel:b.querySelector('[data-tr]').value,same,expiry:b.querySelector('[data-tx]').value,warn:!!b.dataset.warn,files:later?[]:files});}
 if(!later&&T.some(t=>t.same)&&!T[0].files.length)return fail('Please upload the combined file under Traveller 1.',blocks[0].querySelector('[data-tf]'));
 let emp=d.get('employment')||'';if(emp==='Other')emp='Other – '+((d.get('employment_other')||'').trim()||'not specified');
 const appt=apptw.hidden?'':((d.get('appt_city')||'').trim()||'not given');
 const total=T.reduce((a,t)=>a+t.files.length,0);
 if(total>30)return fail('Please upload up to 30 files in total – WhatsApp us any extra documents.');
 const tooBig=T.flatMap(t=>t.files).find(x=>x.size>10485760&&!/^image\/(jpeg|png|webp)$/.test(x.type));
 if(tooBig)return fail(tooBig.name+' is larger than 10 MB. Please upload a smaller scan (or WhatsApp it to us).');
 if(!d.get('consent'))return fail('Please tick the consent box.');
 btn.disabled=true;const id=uuid(),ref=id.slice(0,8).toUpperCase(),paths=[];
 try{
  let k=0;
  for(let i=0;i<T.length;i++)for(let j=0;j<T[i].files.length;j++){
   k++;msg.textContent=(T[i].files[j].size>3145728?'Preparing':'Uploading')+' file '+k+' of '+total+'…';
   const file=await shrink(T[i].files[j]);
   if(file.size>10485760)throw {user:file.name+' is larger than 10 MB. Please upload a smaller scan (or WhatsApp it to us).'};
   const p='applications/'+id+'/T'+(i+1)+'-'+String(j+1).padStart(2,'0')+'-'+safe(file.name);
   msg.textContent='Uploading file '+k+' of '+total+'…';
   const r=await fetch(SB+'/storage/v1/object/visa-documents/'+p,{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':file.type||'application/octet-stream','x-upsert':'false'},body:file});
   if(!r.ok)throw new Error('upload '+r.status);
   paths.push(p);
  }
  const det=['Entries: '+(d.get('entries')||'Single entry'),'Processing: '+(d.get('speed')||'Standard'),'Passport nationality: '+nat,'Return date: '+(ret||'not given'),'Employment: '+(emp||'not given'),
   'Ever refused a visa: '+d.get('refused'),'Visited US/UK/Schengen/Canada/Australia in last 5 years: '+d.get('history')].concat(appt?['City for visa-centre appointment: '+appt]:[])
   .concat(T.map((t,i)=>'Traveller '+(i+1)+': '+t.name+(t.rel?' ('+t.rel+')':'')+(t.expiry?' – passport expires '+t.expiry+(t.warn?' (⚠ under 6 months validity)':''):'')+(later?'':t.same?' – documents in Traveller 1\'s file':' – '+t.files.length+' file'+(t.files.length==1?'':'s'))));
  if(later)det.push('Documents: client will send them later');
  const un=(d.get('notes')||'').trim();
  const notes=(det.join('\n')+(un?'\n---\n'+un:'')).slice(0,2000);
  const row={id,full_name:d.get('full_name').trim(),phone,email:(d.get('email')||'').trim()||null,country:country.slice(0,60),visa_type:d.get('visa_type'),travel_date:trav||null,travellers:T.length,notes,files:paths};
  const r2=await fetch(SB+'/rest/v1/visa_applications',{method:'POST',headers:{apikey:KEY,Authorization:'Bearer '+(window.RTT_TOKEN||KEY),'Content-Type':'application/json',Prefer:'return=minimal'},body:JSON.stringify(row)});
  if(!r2.ok)throw new Error('save '+r2.status);
  notify('New visa '+(later?'enquiry (documents to follow) ':'documents ')+ref+' – '+row.full_name,'Name: '+row.full_name+'\nPhone: '+row.phone+(row.email?'\nEmail: '+row.email:'')+'\nCountry: '+row.country+'\nVisa type: '+row.visa_type+(trav?'\nTravel date: '+trav:'')+'\nTravellers: '+T.length+'\n'+det.join('\n')+(un?'\nNotes: '+un:'')+'\nFiles uploaded: '+paths.length+(paths.length?' (stored privately in Supabase › Storage › visa-documents/applications/'+id+')':''),row.email||'');
  if(window.rttQuote)window.rttQuote.lock(ref);
  f.reset();tlist.innerHTML='';drawTravellers();syncOther();drawCheck();syncAppt();empow.hidden=true;natw.hidden=true;document.getElementById('refnote').hidden=true;
  const wa='https://wa.me/919843121212?text='+encodeURIComponent((later?'Hi, I saved my visa details on your website and will send my documents. Reference: ':'Hi, I uploaded my visa documents on your website. Reference: ')+ref);
  msg.innerHTML=later?'✅ Thank you! Your details are saved (reference: <b>'+ref+'</b>). Send your documents any time – <a href="'+wa+'" target="_blank" rel="noopener">WhatsApp them to us with this reference</a>, or upload them here.':'✅ Thank you! Your documents were uploaded securely (reference: <b>'+ref+'</b>). Our team will call you shortly. For faster service, <a href="'+wa+'" target="_blank" rel="noopener">WhatsApp us your reference</a>.';
  msg.classList.add('ok');setTimeout(()=>{const pn=document.querySelector('#pay #ptot');if(pn)pn.scrollIntoView({behavior:'smooth',block:'end'});},900);
 }catch(err){msg.textContent=err&&err.user?err.user:'Sorry, the upload did not complete. Please try again, or WhatsApp your documents to 98431 21212.';msg.classList.add('err');}
 btn.disabled=false;
});"""


PREMIND = """<form class="vtrack vrem" id="premind" novalidate><div><b>⏰ Passport expiring soon? Get a free reminder</b><p>Many countries need at least 6 months' passport validity. Tell us your expiry date and we'll WhatsApp you about 9 months before, in time to renew.</p></div>
<div class="vtrk"><input name="rname" maxlength="120" placeholder="Your name" autocomplete="name" aria-label="Your name"><input name="rphone" maxlength="20" inputmode="tel" placeholder="Mobile number" autocomplete="tel" aria-label="Mobile number"><label class="rexp">Passport expiry<input name="rexp" type="date" aria-label="Passport expiry date"></label><button class="btn gold" type="submit">Remind me</button></div>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="company_website" tabindex="-1" autocomplete="off"></label></div>
<p class="vmsg" role="status" aria-live="polite"></p></form>"""

GROUP_BOX = '<div class="grp" id="vgroup"><div><b>👥 Group visa applications – 10 or more applicants</b><p>For tour groups, corporate delegations, conferences and pilgrimage groups, our visa desk manages the complete process – a consolidated document checklist, verification of every file, form filling and coordinated visa-centre appointments – with a dedicated coordinator for your group.</p></div><div class="grpbtn"><a class="btn gold" href="https://wa.me/919843121212?text=Hello%20The%20Real%20Tours%20and%20Travels%2C%20we%20would%20like%20assistance%20with%20a%20group%20visa%20application.%0ADestination%20country%3A%20%0ANumber%20of%20applicants%3A%20%0ATravel%20dates%3A%20%0AGroup%20type%20%28corporate%20/%20tour%20/%20pilgrimage%20/%20other%29%3A%20" target="_blank" rel="noopener">💬 WhatsApp our visa desk</a><a class="btn outline" href="tel:+919843121212">📞 +91 98431 21212</a><a class="btn outline" href="mailto:operations@therealtoursandtravels.com?subject=Group%20visa%20application">✉️ Email us</a></div></div>'

VISA_PTOT = """<div class="ptot" id="ptot"><p class="ptl" id="pt_what">Choose your visa option above (or in the upload form) to see the amount to pay.</p>
<div class="ptamt" id="pt_amt_w" hidden><span>Total to pay</span><b id="pt_amt">₹0</b><small>including GST</small></div><p class="pdlines" id="pt_disc_lines"></p><div class="pdisc" id="pt_disc" hidden><div class="pdrow"><input id="pt_cin" placeholder="Have a coupon code?" maxlength="20" autocapitalize="characters" autocomplete="off"><button type="button" class="btn outline" id="pt_cbtn">Apply</button></div><p class="pdmsg" id="pt_cmsg"></p><p class="pdpts" id="pt_pts" hidden></p></div>
<ol class="ptsteps"><li>Upload your documents above – you get a reference number.</li><li>Tap <b>Pay securely</b>. The exact amount is filled in for you – nothing to type.</li><li>Pay by UPI, card, net banking or wallet and get an instant confirmation.</li></ol>
<div class="paynow" id="pt_paywrap" hidden><button type="button" class="btn gold paybtn" id="pt_paybtn">🔒 Pay securely</button><p class="pdmsg" id="pt_paymsg" role="status" aria-live="polite"></p><p class="paysec">🔒 Secured by Razorpay · By paying you agree to our <a href="../terms/">Terms</a> and <a href="../cancellation-refund-policy/">Cancellation &amp; Refund Policy</a>.</p></div>
<div id="pt_done"></div></div>"""

VISA_PAY_JS = r"""<script src="/js/rewards.js?v=3" defer></script><script src="/js/pay.js?v=1" defer></script><script>
window.addEventListener('load',function(){
const D=window.VFD,f=document.getElementById('vform');if(!D||!f)return;
const csel=f.querySelector('select[name=country]'),vs=document.getElementById('vopt'),vw=document.getElementById('voptw'),ql=document.getElementById('vqline');
const SCG=D.sc?Math.round(D.sc*(1+D.gst/100)):0,inr=n=>'₹'+Number(n).toLocaleString('en-IN');
const byName={};Object.entries(D.names).forEach(([c,n])=>byName[n]=c);
let locked=null;
function fill(){const code=byName[csel.value],keep=vs.value;vs.innerHTML='';
 const rs=D.rows.map((r,i)=>[r,i]).filter(([r])=>r.c===code);
 if(!rs.length){vw.hidden=true;upd();return;}
 vs.innerHTML='<option value="">Select visa option</option>'+rs.map(([r,i])=>r.o.map((o,k)=>'<option value="'+i+':'+k+'">'+(rs.length>1?r.n.replace(' (Schengen)','')+' – ':'')+o.name+(o.entry&&o.entry!=='—'?' ('+o.entry+')':'')+(o.price?' – '+inr(o.price+SCG):'')+'</option>').join('')).join('');
 vw.hidden=false;if([...vs.options].some(x=>x.value===keep))vs.value=keep;upd();}
function pick(){const v=vs.value;if(!v||vw.hidden)return null;const [i,k]=v.split(':').map(Number);return {r:D.rows[i],o:D.rows[i].o[k]};}
const $=i=>document.getElementById(i);
function quote(p,n){return {label:p.r.n+' – '+p.o.name+(p.o.note?' <small>('+p.o.note+')</small>':''),n,each:p.o.price+SCG,total:(p.o.price+SCG)*n,key:p.r.n+'|'+p.o.name+'|'+(p.o.entry||'')};}
function show(q){const what=$('pt_what'),aw=$('pt_amt_w'),pw=$('pt_paywrap');
 if(q&&q.total){what.innerHTML='<b>'+q.label+'</b><br>'+q.n+' applicant'+(q.n>1?'s':'')+' × '+inr(q.each)+(q.ref?' · Reference <b>'+q.ref+'</b>':'');$('pt_amt').textContent=inr(q.total);$('pt_amt').dataset.base=q.total;window.rttApplyDisc&&rttApplyDisc();aw.hidden=false;pw.hidden=false;$('pt_paybtn').hidden=false;$('pt_paybtn').innerHTML=q.ref?'🔒 Pay '+($('pt_amt').textContent)+' securely':'⬆ Upload documents first – then pay '+($('pt_amt').textContent);}
 else{aw.hidden=true;pw.hidden=true;what.innerHTML=q&&q.ref?'Reference <b>'+q.ref+'</b> – our team will confirm the price for your visa and send you a <b>secure payment link</b> on WhatsApp. No need to pay now.':'Choose your visa option above (or in the upload form) to see the amount. You can pay online right after uploading your documents. For other countries our team confirms the price and sends you a secure payment link.';}}
window.rttAmtChanged=function(){if(locked&&locked.total&&locked.ref)$('pt_paybtn').innerHTML='🔒 Pay '+$('pt_amt').textContent+' securely';};
function upd(){if(locked)return;const p=pick(),n=Math.max(1,parseInt(f.travellers.value)||1);
 if(p&&p.o.price){const q=quote(p,n);ql.innerHTML='💳 <b>'+inr(q.each)+'</b> per applicant incl. GST · <b>'+inr(q.total)+'</b> for '+n+' applicant'+(n>1?'s':'');show(q);}
 else{ql.textContent=p?'Price confirmed by our team on WhatsApp.':'';show(null);}}
function gst(){const on=$('g_b2b')&&$('g_b2b').checked,g=on?($('g_gstin').value||'').trim().toUpperCase():'';const st=$('g_state');return {gstin:g||null,company:on?($('g_co').value||'').trim()||null:null,state:st?st.options[st.selectedIndex].text:null};}
csel.addEventListener('change',fill);vs.addEventListener('change',upd);f.travellers.addEventListener('input',upd);
$('pt_paybtn').addEventListener('click',function(){if(!locked||!locked.ref){const u=document.getElementById('upload')||f;if(u.hidden)u.hidden=false;u.scrollIntoView({behavior:'smooth'});return;}if(!locked.total)return;rttPay({btn:this,msg:$('pt_paymsg'),kind:'visa',ref:locked.ref,option:locked.key,extra:gst(),
 done:function(v){$('pt_disc').hidden=true;$('gcalc').hidden=true;$('pt_done').innerHTML=rttPaidHtml(v,'Our visa team will review your documents and keep you updated on WhatsApp.');$('pt_done').scrollIntoView({behavior:'smooth',block:'center'});}});});
window.rttQuote={set(i,k){const r=D.rows[i];if(!r)return;csel.value=D.names[r.c];csel.dispatchEvent(new Event('change'));vs.value=i+':'+k;upd();},
 lock(ref){const p=pick(),n=Math.max(1,parseInt(f.travellers.value)||1);locked=p&&p.o.price?Object.assign(quote(p,n),{ref}):{ref};$('pt_done').innerHTML='';$('pt_paymsg').textContent='';show(locked);if(locked.total&&window.rttDiscBox)rttDiscBox(ref,'visa');
  setTimeout(()=>{const m=document.getElementById('vmsg');if(m)m.insertAdjacentHTML('beforeend',locked.total?' <br><b>Next step:</b> <a href="#pay">pay '+inr(locked.total)+' securely below →</a>':' <br>Our team will confirm the price and send you a secure payment link.');document.getElementById('pay').scrollIntoView({behavior:'smooth'});},50);}};
f.addEventListener('input',()=>{if(locked&&document.activeElement&&f.contains(document.activeElement)){locked=null;$('pt_disc').hidden=true;upd();}});
fill();});
</script>"""

PASS_PTOT = """<div class="ptot" id="ptot"><p class="ptl" id="pt_what">Choose a passport service above to see the amount to pay.</p>
<label class="ptbk" id="pt_bkw" hidden>Passport booklet <select id="pt_bk"><option value="36">36 pages</option><option value="60">60 pages</option></select></label>
<div class="ptamt" id="pt_amt_w" hidden><span>Total to pay</span><b id="pt_amt">₹0</b><small>government fee + our service charge, GST included</small></div><p class="pdlines" id="pt_disc_lines"></p><div class="pdisc" id="pt_disc" hidden><div class="pdrow"><input id="pt_cin" placeholder="Have a coupon code?" maxlength="20" autocapitalize="characters" autocomplete="off"><button type="button" class="btn outline" id="pt_cbtn">Apply</button></div><p class="pdmsg" id="pt_cmsg"></p><p class="pdpts" id="pt_pts" hidden></p></div>
<ol class="ptsteps"><li>Upload your documents above – you get a reference number.</li><li>Tap <b>Pay securely</b>. The exact amount is filled in for you – nothing to type.</li><li>Pay by UPI, card, net banking or wallet and get an instant confirmation.</li></ol>
<div class="paynow" id="pt_paywrap" hidden><button type="button" class="btn gold paybtn" id="pt_paybtn">🔒 Pay securely</button><p class="pdmsg" id="pt_paymsg" role="status" aria-live="polite"></p><p class="paysec">🔒 Secured by Razorpay · By paying you agree to our <a href="../terms/">Terms</a> and <a href="../cancellation-refund-policy/">Cancellation &amp; Refund Policy</a>.</p></div>
<div id="pt_done"></div></div>"""

PASS_PAY_JS = r"""<script src="/js/rewards.js?v=3" defer></script><script src="/js/pay.js?v=1" defer></script><script>
(function(){
const R=__RATES__,N=__NAMES__,$=i=>document.getElementById(i),f=document.getElementById('vform');if(!f)return;
const csel=f.querySelector('select[name=country]'),inr=n=>'₹'+Number(n).toLocaleString('en-IN');const byN={};Object.entries(N).forEach(([c,n])=>byN[n]=c);
const up=$('upload');let locked=null;
function showUp(){if(up.hidden)up.hidden=false;}
if(/^#(upload|pay)/.test(location.hash))setTimeout(()=>{showUp();const t=document.querySelector(location.hash);if(t)t.scrollIntoView();},60);
document.addEventListener('click',e=>{const l=e.target.closest('a[href^="#upload"],a[href^="#pay"]');if(l)showUp();},true);
function price(c,bk,n){const r=R[c];if(!r||r.govt_fee==null)return null;const has60=!!r.govt_fee_60;bk=has60&&String(bk)==='60'?'60':'36';return {c,label:N[c],n,bk,has60,each:(bk==='60'?r.govt_fee_60:r.govt_fee)+r.service_charge};}
function q(){return price(byN[csel.value],$('pt_bk').value,Math.max(1,parseInt(f.travellers&&f.travellers.value)||1));}
function show(x){const w=$('pt_what');$('pt_bkw').hidden=!(x&&x.has60);if(x&&x.has60)$('pt_bk').value=x.bk;
 if(x){w.innerHTML='<b>'+x.label+'</b>'+(x.has60?' · '+x.bk+' pages':'')+'<br>'+x.n+' applicant'+(x.n>1?'s':'')+' × '+inr(x.each)+(x.ref?' · Reference <b>'+x.ref+'</b>':'');$('pt_amt').textContent=inr(x.each*x.n);$('pt_amt').dataset.base=x.each*x.n;window.rttApplyDisc&&rttApplyDisc();$('pt_amt_w').hidden=false;$('pt_paywrap').hidden=false;$('pt_paybtn').hidden=false;$('pt_paybtn').innerHTML=x.ref?'🔒 Pay '+$('pt_amt').textContent+' securely':'⬆ Upload documents first – then pay '+$('pt_amt').textContent;}
 else{w.textContent='Choose a passport service above to see the amount. You can pay online right after uploading your documents.';$('pt_amt_w').hidden=true;$('pt_paywrap').hidden=true;}}
window.rttAmtChanged=function(){if(locked&&locked.each&&locked.ref)$('pt_paybtn').innerHTML='🔒 Pay '+$('pt_amt').textContent+' securely';};
function upd(){if(locked)return;show(q());}
csel.addEventListener('change',upd);if(f.travellers)f.travellers.addEventListener('input',upd);
// booklet: after upload, keep the uploaded service and number of applicants – only the booklet price changes
$('pt_bk').addEventListener('change',()=>{if(locked&&locked.c){const x=price(locked.c,$('pt_bk').value,locked.n);if(x){x.ref=locked.ref;locked=x;show(x);}}else upd();});
document.querySelectorAll('[data-papply]').forEach(b=>b.addEventListener('click',()=>{locked=null;$('pt_done').innerHTML='';showUp();csel.value=N[b.dataset.papply];csel.dispatchEvent(new Event('change'));upd();up.scrollIntoView({behavior:'smooth'});}));
$('pt_paybtn').addEventListener('click',function(){if(!locked||!locked.ref){showUp();up.scrollIntoView({behavior:'smooth'});return;}if(!locked.each)return;rttPay({btn:this,msg:$('pt_paymsg'),kind:'passport',ref:locked.ref,booklet:locked.bk,
 done:function(v){$('pt_disc').hidden=true;$('gcalc').hidden=true;$('pt_bkw').hidden=true;$('pt_done').innerHTML=rttPaidHtml(v,'We will now fill your application and book your Passport Seva Kendra appointment.');$('pt_done').scrollIntoView({behavior:'smooth',block:'center'});}});});
window.rttPass={lock(ref){const x=q();locked=x?Object.assign(x,{ref}):{ref};$('pt_done').innerHTML='';$('pt_paymsg').textContent='';
 if(x){show(locked);if(window.rttDiscBox)rttDiscBox(ref,'passport');}else{$('pt_what').innerHTML='Reference <b>'+ref+'</b> – our team will confirm the amount and send you a secure payment link.';$('pt_paywrap').hidden=true;$('pt_amt_w').hidden=true;}
 setTimeout(()=>{const m=document.getElementById('vmsg');if(m)m.innerHTML='✅ Documents received (reference: <b>'+ref+'</b>).<br><b>Next step:</b> '+(x?'<a href="#pay">pay '+inr(x.each*x.n)+' securely below</a> – we then book your appointment.':'our team will call you with the amount and a secure payment link.');document.getElementById('pay').scrollIntoView({behavior:'smooth'});},80);}};
f.addEventListener('input',e=>{if(locked&&f.contains(e.target)){locked=null;$('pt_disc').hidden=true;upd();}});
upd();})();
</script>"""

VF_PARAM_JS = """<script>(function(){const code=new URLSearchParams(location.search).get('country');const D=window.VFD;if(!code||!D)return;const i=D.rows.findIndex(r=>r.c===code);if(i<0)return;const c=document.getElementById('vf_c'),j=document.getElementById('vf_j');c.value=String(i);c.dispatchEvent(new Event('change'));if(j.options.length===1){document.getElementById('vf_go').click();}else{setTimeout(()=>{document.getElementById('find').scrollIntoView({behavior:'smooth'});j.focus();},300);}})();</script>"""

def vguides(ITEMS):
    import re as _re
    S = {"uae": "dubai-uae", "uk": "uk", "usa": "usa", "schengen": "schengen", "southkorea": "south-korea", "newzealand": "new-zealand", "srilanka": "sri-lanka", "hongkong": "hong-kong"}
    seen = set(); links = []
    for (c, f, n, _h, _d) in ITEMS:
        if c in seen or c == "nepal":
            continue
        seen.add(c)
        slug = S.get(c, _re.sub(r"[^a-z0-9]+", "-", n.split("/")[0].lower()).strip("-"))
        links.append(f'<a class="tlink" href="{slug}/">{f} {n.replace(" / UAE", "")}</a>')
    return '<section class="alt"><div class="wrap"><h2>Visa guides by country</h2><p class="lead">Documents, when to apply and price for each country.</p><div class="tlinks">' + "".join(links) + "</div></div></section>"

VISA_CSS = """
.pdlines{margin:0;font-size:13.5px;color:var(--muted)}.pdlines:empty{display:none}.pdisc{display:grid;gap:6px;border-top:1px dashed var(--line);padding-top:10px}.pdisc[hidden]{display:none}.pdrow{display:flex;gap:8px}.pdrow input{flex:1;min-width:0;font:500 15px 'Jost',sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:10px;text-transform:uppercase}.pdrow .btn,.pdpts .btn{padding:8px 16px;font-size:14px}.pdmsg{margin:0;font-size:13.5px}.pdmsg:empty{display:none}.pdmsg.ok{color:#1b7a3a}.pdmsg.err{color:#b3121a}.pdpts{margin:0;font-size:14px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}.pdpts[hidden]{display:none}
.pfind{grid-template-columns:1fr auto!important;margin-bottom:6px}@media(max-width:720px){.pfind{grid-template-columns:1fr!important}}.pfind+.vmsg:empty{display:none}#pf_box{scroll-margin-top:150px;margin-top:14px}
.ptotal{font-size:24px;color:var(--ink)}.ptbk{display:flex;align-items:center;gap:10px;font-weight:500;font-size:14.5px}.ptbk select{font:500 15px 'Jost',sans-serif;padding:8px 10px;border:1px solid var(--line);border-radius:10px}.ptbk[hidden]{display:none}.ptsteps{margin:0;padding-left:20px;font-size:14px;color:var(--ink);display:grid;gap:4px}.ptwa{justify-self:start}
.vmode>.grow:first-child,.vmode .gst8,.vmode .gtab,.vmode #g_out{display:none!important}
.ptot{background:var(--bg);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:14px 0;text-align:left;display:grid;gap:10px}
.paynow{text-align:center;padding:6px 0 2px}.paynow form{margin:10px 0 4px;min-height:50px}.paysec{font-size:13px;color:var(--muted);margin:6px 0 0}
.paynow[hidden]{display:none}.paybtn{font-size:17px;padding:14px 26px;min-width:240px;margin:12px 0 4px}.paybtn[hidden]{display:none}.paybtn:disabled{opacity:.7;cursor:wait}.paidok{background:#eef7f0;border:1px solid #b9dcc3;color:#1d4d2c;border-radius:14px;padding:14px 16px;margin-top:12px;text-align:left;line-height:1.6}
.ptl{margin:0;font-size:15px}.ptamt{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;border-top:1px dashed var(--line);padding-top:10px}.ptamt span{font-size:14px;color:var(--muted)}.ptamt b{font-size:30px;color:var(--wine)}.ptamt small{color:var(--muted)}
.ptman{display:grid;gap:6px;font-weight:500;font-size:14.5px;color:var(--wine)}.ptman input{font:500 16px 'Jost',sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:12px;max-width:260px}
.ptnote{margin:0;font-size:13.5px;color:var(--muted)}.vqline{margin:6px 0 0;font-size:14.5px;color:var(--wine)}.vqline:empty{display:none}
.vfind{display:grid;grid-template-columns:1fr 1fr auto;gap:12px;align-items:end;background:#fff;border:1px solid var(--line);border-radius:18px;padding:16px;box-shadow:0 10px 30px rgba(60,20,25,.06)}
.vfind label{display:grid;gap:6px;margin:0}.vfind label span{font-size:13px;color:var(--muted);letter-spacing:.3px}
.vfind select{font:500 16px 'Jost',sans-serif;padding:12px;border:1px solid var(--line);border-radius:12px;background:var(--bg);width:100%}
.vfind .btn{height:48px;white-space:nowrap}
@media(max-width:720px){.vfind{grid-template-columns:1fr}}
.vcards{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px;margin-top:18px}
.vfcount,.vfnote{grid-column:1/-1;margin:4px 0}
.vcard{background:#fff;border:1px solid var(--line);border-top:3px solid var(--wine);border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:10px}
.vctop{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}.vctop h3{margin:0;font-size:18px;color:var(--wine);font-family:'Playfair Display',serif}
.vcent{font-size:12px;padding:3px 10px;border-radius:999px;background:var(--bg);border:1px solid var(--line);white-space:nowrap}
.vcard dl{margin:0;display:grid;grid-template-columns:1fr 1fr;gap:8px 12px}.vcard dt{font-size:12px;color:var(--muted)}.vcard dd{margin:0;font-size:14px;font-weight:500}
.vcprice{display:flex;align-items:baseline;gap:8px;border-top:1px dashed var(--line);padding-top:10px}.vfp{font-size:22px;color:var(--ink)}.vfp-r{font-size:17px;color:var(--wine)}.vcprice small{color:var(--muted)}
.vcp2{flex-direction:column;align-items:stretch;gap:4px}.vcpl{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}.vcpl span{flex:1 1 auto;font-size:13px;color:var(--muted)}.vcsc b{font-size:15px}.vctot{border-top:1px solid var(--line);padding-top:6px}.vctot b{font-size:20px;color:var(--wine)}.vcnote{margin:2px 0 0;font-size:13px;color:var(--muted)}
.vcdocs summary{cursor:pointer;font-weight:500;color:var(--wine)}.vcdocs ul{margin:8px 0 0;font-size:14px}
.vcbtn{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}.vcbtn .btn{padding:9px 14px;font-size:14px}
.vrem .vtrk input{text-transform:none;min-width:160px}.rexp{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--muted)}.rexp input{min-width:150px}
.vwhen{margin:6px 0 0;font-size:14px;color:var(--ink)}
.vtrack{margin-top:22px;display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;padding:16px 18px;border:1px solid var(--line);border-radius:14px;background:var(--bg)}
.vtrack>div:first-child{flex:1 1 320px}.vtrack b{color:var(--wine)}.vtrack p{margin:4px 0 0;font-size:14px}
.vtrk{display:flex;gap:8px;flex-wrap:wrap}.vtrk input{font:500 15px 'Jost',sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:12px;min-width:220px;text-transform:uppercase}
.vtrack .vmsg{flex-basis:100%;margin:0}.vtrack .vmsg:empty{display:none}
.yn{border:0;padding:0;margin:0;display:grid;gap:8px}.yn legend{font-weight:500;font-size:15px;margin-bottom:8px}
.vnote{margin:0;font-size:13.5px;color:var(--muted);align-self:center}
.vcheck{background:var(--bg);border:1px solid var(--line);border-left:4px solid var(--red);border-radius:14px;padding:14px 18px}
.vcheck h4{margin:4px 0 6px;font-family:'Playfair Display',serif;font-size:18px;color:var(--wine)}.vcheck ul{margin:0 0 8px;padding-left:20px}.vcheck li{margin:3px 0}.vcheck p{margin:4px 0}
.tlist{display:grid;gap:14px}.tblock{border:1px solid var(--line);border-radius:16px;padding:14px 16px;background:#fff;display:grid;gap:10px}
.tblock h4{margin:0;font-family:'Playfair Display',serif;font-size:18px;color:var(--wine)}
.tminor{margin:0;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:10px 14px;font-size:14px}.famnote{background:#fdf0f0;border-radius:12px;padding:10px 14px}.appt{display:grid;gap:6px}
.pwarn{margin:0;background:#fff4e5;border:1px solid #f2c48b;color:#7a4300;border-radius:12px;padding:10px 14px;font-size:14px}.pwarn a{color:var(--crimson);font-weight:500}

.gcalc{text-align:left;margin:16px 0 6px;display:grid;gap:12px}.grow{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.gcalc label{display:grid;gap:6px;font-weight:500;font-size:14.5px;color:var(--wine)}.gcalc small{font-weight:400;color:var(--muted);font-size:12.5px}
.gin{display:flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:12px;padding:0 12px;background:#fff}.gin input{border:0;outline:0;font:500 17px 'Jost',sans-serif;padding:11px 0;width:100%;background:none}
.gin:focus-within{border-color:var(--red);box-shadow:0 0 0 2px rgba(215,25,31,.15)}.gst8 select{font:400 15px 'Jost',sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:12px;max-width:260px}
.gtab{width:100%;border-collapse:collapse;font-size:15px}.gtab td{padding:8px 4px;border-bottom:1px solid var(--line)}.gtab td:last-child{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.gtot td{font-weight:700;font-size:17px;color:var(--crimson);border-bottom:0;border-top:2px solid var(--wine)}.gnote{font-size:13px;color:var(--muted);margin:0}.gout{margin:0;background:#fff4e5;border:1px solid #f2c48b;color:#7a4300;border-radius:12px;padding:10px 14px;font-size:14px}
@media(max-width:600px){.grow{grid-template-columns:1fr}}
#upload .paybox{margin:28px auto 0}
.gb2b{font-weight:400!important;color:var(--ink)!important}.gcalc .chk{display:flex!important;gap:8px;align-items:flex-start}.gcalc .chk input{width:auto;margin-top:3px}#g_gmsg{font-size:12.5px}
.vtabs{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-bottom:26px}
.vother{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin-top:6px}.vother label{flex:1;min-width:220px;display:grid;gap:6px;font-weight:500}.vother input{font:inherit;padding:12px 14px;border:1px solid var(--line);border-radius:12px}.vother input:focus{outline:2px solid var(--red);border-color:var(--red)}
.vgrp{display:grid;gap:8px;margin-bottom:14px;justify-items:center}.vgl{font-size:13px;font-weight:600;letter-spacing:.6px;text-transform:uppercase;color:var(--muted)}.vgrow{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
.vbadges{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}.vb{font-size:13px;font-weight:600;border-radius:999px;padding:4px 12px;border:1px solid}
.vb-free{color:#17703a;border-color:#cdebd6;background:#eef9f1}.vb-online{color:var(--wine);border-color:var(--line);background:var(--bg)}.vb-visa{color:var(--crimson);border-color:#f1c9cb;background:#fdf0f0}.vb-card{color:var(--ink);border-color:var(--line);background:#fff}
.vtab{border:1px solid var(--line);background:#fff;border-radius:999px;padding:10px 16px;font:500 15px 'Jost',sans-serif;color:var(--ink);cursor:pointer}
.vtab.on,.vtab:hover{border-color:var(--red);color:var(--red);background:#fdf0f0}
.vbox{background:#fff;border:1px solid var(--line);border-radius:20px;padding:30px;box-shadow:0 16px 36px rgba(0,0,0,.05)}
.vhead{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:16px;margin-bottom:10px}
.vhead h3{margin:0;font-size:26px;color:var(--wine)}.vhead .meta{margin:4px 0 0}
.vprice{display:flex;align-items:center;gap:14px;background:var(--bg);border:1px solid var(--line);border-radius:16px;padding:10px 12px 10px 18px}
.vprice span{font-weight:600;color:var(--muted);letter-spacing:1px;text-transform:uppercase;font-size:13px}
.vrates{flex-direction:column;align-items:stretch;gap:10px;min-width:280px}.vrt .vrow{display:flex;justify-content:space-between;gap:14px;align-items:baseline}.vrt .vrow span{font-size:12px}.vrt .vrow b{font-size:19px;color:var(--ink,#222)}.vrt .vrow b em{font-style:normal;font-weight:500;font-size:13px;color:var(--muted)}.vrt .vrow b.ask{font-size:14px;font-weight:600;color:var(--muted)}.vrt small{display:block;color:var(--muted);font-size:12.5px;margin:-2px 0 6px}
.vbox h4{font-family:'Playfair Display',serif;font-size:20px;color:var(--crimson);margin:18px 0 6px}
.vform{background:#fff;border:1px solid var(--line);border-radius:20px;padding:30px;display:grid;gap:16px}
.vform .row{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.vform label{display:grid;gap:6px;font-weight:500;font-size:15px;color:var(--wine)}
.vform small{font-weight:400;color:var(--muted)}
.vform input,.vform select,.vform textarea{font:400 16px 'Jost',sans-serif;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);width:100%}
.vform input:focus,.vform select:focus,.vform textarea:focus{outline:2px solid var(--red);border-color:var(--red)}
.vform .chk{display:flex;gap:10px;align-items:flex-start;font-weight:400;color:var(--muted);font-size:14px}.vform .chk input{width:auto;margin-top:3px}
.flist{display:flex;flex-wrap:wrap;gap:8px}.flist span{background:var(--bg);border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:13px}
.vmsg{margin:0;font-size:15px}.vmsg.ok{color:#17703a;background:#eef9f1;border:1px solid #cdebd6;padding:12px 14px;border-radius:12px}.vmsg.err{color:var(--crimson)}
.vform button{border:0;justify-self:start;cursor:pointer;font-family:inherit}
.vform button[disabled]{opacity:.6;cursor:wait}
@media(max-width:700px){.vform .row{grid-template-columns:1fr}.vbox,.vform{padding:20px}.vhead h3{font-size:22px}.vprice{width:100%;justify-content:space-between}.vtab{font-size:14px;padding:8px 13px}}
"""
