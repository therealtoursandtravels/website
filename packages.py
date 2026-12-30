"""Ready / fixed-price holiday packages page (/holiday-packages/). Data: packages.json."""
import json, os, html

def _load():
    return json.load(open(os.path.join(os.path.dirname(__file__), "packages.json")))["packages"]

def _inr(n):
    s = str(int(n)); last = s[-3:]; rest = s[:-3]
    parts = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:]); rest = rest[:-2]
    if rest: parts.insert(0, rest)
    return "₹" + ",".join(parts + [last]) if parts else "₹" + last

def holiday_packages_page(root, wa_number, cta_band):
    pk = _load()
    cards = []
    for p in pk:
        e = html.escape
        days = p["nights"] + 1
        price = (f'<div class="hpprice"><small>Starting from</small><b>{_inr(p["price"])}</b><small>per person, twin sharing</small></div>'
                 if p.get("price") else '<div class="hpprice"><b class="hpreq">Price on request</b><small>per person</small></div>')
        msg = f'Hi The Real Tours and Travels, I am interested in the {p["name"]} package ({p["nights"]}N/{days}D). Travel date:  Travellers: '
        wa = f'https://wa.me/{wa_number}?text=' + __import__("urllib.parse").parse.quote(msg)
        cards.append(f'''<article class="hpcard" data-type="{p["type"]}" data-tags="{" ".join(p["tags"])}">
<div class="hpimg"><img src="{root}img/{p["img"]}.jpg" alt="{e(p["name"])}" loading="lazy" width="600" height="400"><span class="hpdur">{p["nights"]}N / {days}D</span></div>
<div class="hpbody"><h3>{e(p["name"])}</h3><p class="hproute">📍 {e(p["route"])}</p>
<dl class="hpfacts"><dt>Hotel</dt><dd>{e(p.get("hotel",""))}</dd><dt>Meals</dt><dd>{e(p.get("meals",""))}</dd><dt>Sightseeing</dt><dd>{e(p.get("sightseeing",""))}</dd><dt>Transfers</dt><dd>{e(p.get("transfers",""))}</dd><dt>Flights</dt><dd>{"✓ Included" if p.get("flights") else "✗ Not included"}</dd></dl>
<details class="hpdet"><summary>Highlights &amp; day-wise plan</summary><ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in p["highlights"])}</ul><ol class="hpdays">{"".join(f"<li><b>Day {i}</b> {e(x)}</li>" for i, x in enumerate(p.get("itinerary", []), 1))}</ol></details>
<details class="hpdet"><summary>Inclusions &amp; exclusions</summary><div class="hpie"><div><b>Included</b><ul>{"".join(f"<li>{e(x)}</li>" for x in p["inc"])}</ul></div><div><b>Not included</b><ul>{"".join(f"<li>{e(x)}</li>" for x in p.get("exc", []))}</ul></div></div></details>
<a class="hppdf" href="{root}itineraries/{p["id"]}.pdf" download>⬇ Download PDF itinerary</a>
<div class="hpfoot">{price}<div class="hpbtn"><a class="btn gold" href="{wa}" target="_blank" rel="noopener">Book now</a><a class="btn outline" href="{root}contact/?dest={__import__("urllib.parse").parse.quote(p["name"]+" package")}#enquire">Enquire</a></div></div></div></article>''')
    filters = [("all", "All packages"), ("india", "India"), ("international", "International"), ("honeymoon", "Honeymoon"), ("family", "Family"), ("yatra", "Yatra & pilgrimage"), ("jain", "Jain Yatra")]
    fb = "".join(f'<button type="button" class="hpf{" on" if k == "all" else ""}" data-f="{k}">{t}</button>' for k, t in filters)
    return f"""<section class="hero"><div class="wrap"><div><div class="crumbs"><a href="{root}">Home</a> › Holiday Packages</div><h1>Holiday Packages</h1><p>Ready-made holiday packages with fixed itineraries – pick one, choose your date and book. Want something different? Use Customized Packages.</p><div class="btns"><a class="btn gold" href="{root}customize-your-package/">✨ Customised package enquiry</a></div></div></div></section>
<section class="hpsec"><div class="wrap">
<div class="hpfilters" role="tablist">{fb}</div>
<div class="hpgrid">{"".join(cards)}</div>
<div class="hpjain"><div><span class="kicker">Jain Yatra &amp; pilgrimage</span><h2>Jain Yatras with our own Maharaj</h2><p>Pure Jain food cooked fresh every day, dharamshala or hotel stays near the temples, and an escort with the group. Char Dham and other yatras are planned at a senior-friendly pace.</p></div><div class="btns"><a class="btn gold" href="{root}jain-yatra-tours-with-maharaj/">Jain yatra tours</a><a class="btn outline" href="{root}yatra-tours/">All yatras</a></div></div>
<p class="meta hpnote">Prices are per person on twin sharing and depend on travel dates, hotel availability and flights (flights not included unless mentioned). Our team confirms the final price before you pay. GST and TCS as applicable.</p>
</div></section>
<section><div class="wrap"><h2>Destination guides</h2><div class="tlinks">{"".join(f'<a class="tlink" href="{root}tours/{d["slug"]}/">{d["name"]}</a>' for d in __import__("tours").DEST)}</div></div></section>
<section class="alt"><div class="wrap" style="text-align:center"><h2>Want a different plan?</h2><p class="lead">Choose your own places, days, hotels and car – get an instant itinerary.</p><a class="btn gold" href="{root}customize-your-package/">Create a Customized Package</a></div></section>
{cta_band()}
<script>(function(){{const g=document.querySelector('.hpgrid');document.querySelectorAll('.hpf').forEach(b=>b.addEventListener('click',()=>{{document.querySelectorAll('.hpf').forEach(x=>x.classList.toggle('on',x===b));const f=b.dataset.f;g.querySelectorAll('.hpcard').forEach(c=>{{c.hidden=!(f==='all'||c.dataset.type===f||c.dataset.tags.split(' ').includes(f));}});}}));}})();</script>"""

CSS = """
.hpsec{padding-top:0!important}
.hpfilters{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:0 0 32px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:12px;box-shadow:0 10px 30px rgba(60,20,25,.08)}
.hpf{border:1px solid var(--line);background:#fff;border-radius:999px;padding:8px 18px;font:600 14.5px 'Jost',sans-serif;color:#555;cursor:pointer}
.hpf.on{background:var(--wine);border-color:var(--wine);color:#fff}.hpf:hover:not(.on){border-color:var(--wine);color:var(--wine)}
.hpgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:32px}
.hpcard{background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 6px 18px rgba(60,20,25,.05)}
.hpcard[hidden]{display:none}
.hpimg{position:relative;aspect-ratio:3/2;overflow:hidden}.hpimg img{width:100%;height:100%;object-fit:cover;display:block}
.hpdur{position:absolute;left:12px;top:12px;background:rgba(255,255,255,.94);color:var(--wine);font-weight:700;font-size:13px;padding:4px 10px;border-radius:999px}
.hpbody{padding:24px;display:flex;flex-direction:column;gap:16px;flex:1}
.hpbody h3{margin:0;font-family:'Playfair Display',serif;font-size:21px;color:var(--ink)}
.hproute{margin:-6px 0 0;font-size:15px;line-height:1.5;color:var(--muted)}
.hpdet summary{cursor:pointer;font-weight:600;color:var(--wine);font-size:15px;padding:3px 0}.hpdet ul{margin:8px 0 0;font-size:14px}
.hpfoot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:20px}
.hpprice{display:grid}.hpprice small{font-size:12px;color:var(--muted)}.hpprice b{font-size:22px;color:var(--ink)}.hpprice b.hpreq{font-size:17px;color:var(--wine)}
.hpbtn{display:flex;gap:8px}.hpbtn .btn{padding:9px 16px;font-size:14px}
.hpnote{margin-top:18px;text-align:center}
.hpfacts{display:grid;grid-template-columns:auto 1fr;gap:9px 16px;margin:0;padding:18px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);font-size:14.5px;line-height:1.45}.hpfacts dt{font-weight:600;color:var(--muted)}.hpfacts dd{margin:0;color:var(--ink)}
.hpdays{margin:8px 0 0;padding-left:0;list-style:none;font-size:13.5px}.hpdays li{margin:9px 0;line-height:1.5}.hpdays b{color:var(--wine);margin-right:4px}
.hpie{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:13.5px;margin-top:8px}.hpie ul{margin:4px 0 0;padding-left:16px}@media(max-width:480px),(min-width:721px) and (max-width:1240px){.hpie{grid-template-columns:1fr}}
@media(max-width:560px){.hpgrid{gap:26px}.hpbody{padding:22px 20px 24px}}
.hppdf{font-size:14px;font-weight:600;color:var(--red);text-decoration:none}
.hpjain{margin-top:44px;display:flex;flex-wrap:wrap;gap:18px;justify-content:space-between;align-items:center;background:#fff;border:1px solid var(--line);border-left:5px solid var(--red);border-radius:18px;padding:22px}.hpjain h2{margin:4px 0 6px}.hpjain p{margin:0;max-width:640px;color:var(--muted)}
"""
