"""Day-wise sample plan, inclusions / exclusions and a WhatsApp button for service pages (Jain Yatra, Senior Citizen Tours).
No prices and no hotel names here. The Jain plan is read from packages.json, so both places always match."""
import json, os
from html import escape as E

_P = {p["id"]: p for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "packages.json"), encoding="utf-8"))["packages"]}


def _jain():
    p = _P["jain-shikharji"]
    return dict(title="Sample plan: Shikharji yatra with our Maharaj", dur=f'{p["nights"]} nights / {p["nights"] + 1} days',
                note="Palitana, Girnar, Ranakpur, Nakoda and Shankheshwar yatras are planned in the same way.",
                days=p["itinerary"], inc=["Stay in a dharamshala or hotel near the temples", "All meals: pure Jain food cooked by our own Maharaj", "Kolkata pick-up and drop by AC coach or cab", "Tour escort with the group"],
                exc=p["exc"], more=("tours/jain-yatra-package/", "See the full Shikharji package"), wa="I want details of a Jain Yatra with Maharaj. Tirth, dates and number of people:")


PLANS = {
    "jain-yatra-tours-with-maharaj": _jain,
    "senior-citizen-tours": lambda: dict(
        title="Sample plan: Kerala at an easy pace", dur="6 nights / 7 days",
        note="Only two hotel changes and no early starts. The same easy pace works for Kashmir, Rajasthan, Dubai, Singapore or a yatra.",
        days=["Arrive in Kochi. Wheelchair help at the airport, transfer to the hotel and rest", "Kochi: Fort Kochi and the Chinese fishing nets in the morning, free afternoon",
              "Drive to Munnar with tea and rest stops. Free evening", "Munnar: tea gardens and viewpoints by car, back before lunch",
              "Drive to Alleppey after breakfast, with a lunch stop on the way", "Alleppey: a relaxed backwater cruise, then an evening at leisure", "Transfer to Kochi airport for the flight home"],
        inc=["Hotels with a lift or ground-floor rooms, in the category you choose", "Daily breakfast. Vegetarian or Jain food arranged on request", "Private AC car with driver for all transfers and sightseeing", "Wheelchair request with the airline", "Our team on call 24 x 7 during the trip"],
        exc=["Flights / train tickets (we can book them for you)", "Lunch, dinner and entry tickets not mentioned", "Travel insurance (senior citizen plans available)", "Personal expenses and tips", "GST as applicable"],
        more=("customize-your-package/", "Plan your own trip day by day"), wa="I want details of a senior citizen tour. Place, dates and number of people:"),
}


def section(slug, wa):
    if slug not in PLANS:
        return ""
    from urllib.parse import quote
    p = PLANS[slug]()
    ul = lambda xs: "".join(f"<li>{E(x)}</li>" for x in xs)
    days = "".join(f"<li><b>Day {i}</b><span>{E(d)}</span></li>" for i, d in enumerate(p["days"], 1))
    link = "https://wa.me/919843121212?text=" + quote("Hi The Real Tours and Travels, " + p["wa"] + " ")
    return f"""<section id="plan"><div class="wrap"><div class="splan"><div><h2>{E(p["title"])}</h2><p class="spl-d">{p["dur"]}</p><ol>{days}</ol><p>{E(p["note"])}</p></div>
<div class="spl-s"><h3>Included</h3><ul class="ticks">{ul(p["inc"])}</ul><h3>Not included</h3><ul class="spl-x">{ul(p["exc"])}</ul>
<a class="btn gold" href="{link}" target="_blank" rel="noopener">Ask on WhatsApp</a><a class="spl-m" href="../{p["more"][0]}">{E(p["more"][1])} ›</a></div></div></div></section>"""


CSS = """
.splan{display:grid;grid-template-columns:7fr 5fr;gap:44px;align-items:start}.splan h2{margin:0 0 4px;text-align:left}.spl-d{color:#9b3a3f;font-weight:600;margin:0 0 16px}
.splan ol{list-style:none;margin:0 0 16px;padding:0}.splan ol li{display:grid;grid-template-columns:64px 1fr;gap:14px;padding:13px 0;border-top:1px solid var(--line);line-height:1.5}.splan ol b{color:#9b3a3f}
.spl-s{background:#faf8f5;border:1px solid var(--line);border-radius:18px;padding:22px 24px}.spl-s h3{margin:0 0 8px;font-size:19px}.spl-s ul{margin:0 0 18px}.spl-x{padding-left:20px;line-height:1.6}.spl-s .btn{width:100%;text-align:center;justify-content:center;box-sizing:border-box}
.spl-m{display:block;text-align:center;margin-top:12px;color:#8f1d24;font-weight:600;text-decoration:none}
@media(max-width:900px){.splan{grid-template-columns:1fr;gap:22px}.spl-s{padding:18px}.splan ol li{grid-template-columns:56px 1fr;gap:10px}}
"""
