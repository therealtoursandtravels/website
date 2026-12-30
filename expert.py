"""Home page sections that carry the brand position (owner, 30 Dec 2026): trust and personal care, not cheap tickets.
section() = a real person plans the trip      onestop() = everything in one place
Never write "no chatbot" anywhere while Jaya, the AI assistant, is on the site: say that calls and WhatsApp are answered by a person."""

ASK = "Chat with an Expert on WhatsApp"

STEPS = [
 ("Tell us about your family", "Who is travelling, what everyone eats, how much walking suits your parents, and the dates you have."),
 ("Your expert plans the trip", "The route, hotels, meals and visas are worked out for you, and changed until you are happy with them."),
 ("We stay with you until you are home", "The same team is on call and WhatsApp 24×7 while you travel."),
]


def buttons(wa, tel, phone):
    return (f'<div class="btns xpb"><a class="btn gold" href="{wa}" target="_blank" rel="noopener">{ASK}</a>'
            f'<a class="btn outline" href="tel:{tel}">Call {phone}</a></div>')


def section(wa, tel, phone, root=""):
    steps = "".join(f"<li><b>{h}</b><span>{t}</span></li>" for h, t in STEPS)
    return (f'<section class="xp"><div class="wrap xpg"><div class="xpt"><h2>A real travel expert plans your trip</h2>'
            f'<p>Call or WhatsApp us and a person from our team answers, not a bot. We are a family-run travel agency and have been planning trips since 1981.</p>'
            f'<ol>{steps}</ol>{buttons(wa, tel, phone)}</div>'
            f'<img src="{root}img/h-mapplan.jpg" alt="Planning a trip route on a map" loading="lazy" width="1600" height="1000"></div></section>')


# (name, line, link)
ONE = [
 ("Flights", "Domestic and international", "flights-hotels/#flights"),
 ("Hotels", "Chosen to suit your family", "flights-hotels/#hotels"),
 ("Visa", "Documents, forms and appointments", "visa/"),
 ("Passport", "New passports and renewals", "passport/"),
 ("Travel insurance", "Medical and trip cover", "insurance/"),
 ("Meals", "Vegetarian and pure Jain food", "jain-yatra-tours-with-maharaj/"),
]


def onestop(more, root=""):
    c = "".join(f'<a href="{root}{l}"><b>{h}</b><span>{t}</span></a>' for h, t, l in ONE)
    return (f'<section class="one" id="services"><div class="wrap"><h2>Everything for your trip in one place</h2>'
            f'<p class="onel">One team looks after all of it, so you do not have to run between an airline, a hotel and a visa office.</p>'
            f'<div class="oneg">{c}</div><details class="svcmore"><summary>See all our services</summary><div class="grid">{more}</div></details></div></section>')


CSS = """
.xp{padding:72px 0!important;background:#faf6f4}.xpg{display:grid;grid-template-columns:1.15fr 1fr;gap:64px;align-items:center}.xpg>img{width:100%;height:100%;max-height:560px;object-fit:cover;border-radius:18px;display:block}
.xp h2,.one h2{font-size:clamp(26px,2.9vw,38px);line-height:1.18;margin:0 0 14px;text-align:left;text-wrap:balance}.xpt>p,.onel{color:#4a4546;font-size:17px;line-height:1.6;margin:0 0 26px;max-width:600px}
.xp ol{list-style:none;counter-reset:x;margin:0 0 30px;padding:0;display:grid;gap:20px}.xp li{counter-increment:x;position:relative;padding-left:52px}.xp li:before{content:counter(x);position:absolute;left:0;top:2px;width:34px;height:34px;border-radius:50%;border:1.5px solid #9b3a3f;color:#9b3a3f;font-weight:600;display:grid;place-items:center}
.xp li b{display:block;font-size:17.5px;color:var(--ink)}.xp li span{display:block;color:var(--muted);font-size:16px;line-height:1.5;margin-top:2px}
.xpb{display:flex;flex-wrap:wrap;gap:12px;margin:0}.xpb .btn,.band .btn.gold{background:#9b3a3f;border-color:#9b3a3f;box-shadow:none}.xpb .btn.outline{background:none;color:#9b3a3f}
.one{padding:64px 0 24px!important}.oneg{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid var(--line)}.oneg a{display:block;padding:22px 20px 22px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--ink)}.oneg b{display:block;font-family:'Playfair Display',serif;font-size:20px}.oneg span{color:var(--muted);font-size:15.5px}.oneg a:hover b{color:#9b3a3f}
.one .svcmore{margin-top:30px}
.hcall{display:flex;flex-wrap:wrap;align-items:center;gap:12px 22px}.hcall>a:last-child{color:var(--wine);font-weight:600;font-size:16.5px;text-decoration:underline;text-underline-offset:4px;white-space:nowrap}
.ofh{padding:36px 0 40px!important}.ofh .dls{margin:0}
html.is-app .xp,html.is-app .one,html.is-app .ofh{display:none!important}
@media(max-width:900px){.hone .homecpt{padding-bottom:112px!important}.xp{padding:48px 0!important}.xpg{grid-template-columns:1fr;gap:30px}.xpg>img{order:-1;height:auto;aspect-ratio:16/10}.hcall>a:last-child{color:#fff;font-size:15.5px}.one{padding:44px 0 16px!important}.oneg{grid-template-columns:1fr 1fr;column-gap:18px}.oneg a{padding:18px 0}.oneg b{font-size:18px}.xpb .btn{flex:1 1 100%;text-align:center;justify-content:center}}
@media(max-width:385px){.htl{font-size:13.5px}.htl li+li:before{margin:0 7px}}
"""
