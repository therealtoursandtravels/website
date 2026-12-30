"""Share picture (1200 x 630) for each page: what people see when a link is sent on WhatsApp, Facebook or LinkedIn.
A picture is made once and kept in img/og/. The name changes when the title, photo or design changes, so WhatsApp picks up the new one."""
import hashlib, os, re, html
ROOT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ROOT, "img", "og"); DESIGN = "1"
USED = set()
# short headline and line for the card; other pages use their own title
CARD = {"/": ("Travel, planned with care", "Holidays, flights, hotels and visas", "h-ladakh.jpg"),
 "/account/": ("Your travel account", "Trips, enquiries and passport dates in one place", "h-window.jpg"),
 "/agent/": ("Travel agents, partner with us", "Net rates, own wallet, your logo on tickets", "h-singapore.jpg"),
 "/flights-hotels/": ("Flights, hotels and cruises", "Tell us your dates, we find the best option"),
 "/about/": ("About us", "A family travel company from Mumbai"), "/contact/": ("Talk to us", "A real travel expert, on call and WhatsApp"),
 "/visa/": ("Visa services", "Documents and guidance"), "/offers/": ("Offers and rewards", "For your next holiday"),
 "/insurance/": ("Travel insurance", "Get a quotation for your trip"), "/travel-insurance/": ("Travel insurance", "For every trip, in India and abroad"),
 "/forex/": ("Forex card and currency", "For your trip abroad"), "/blog/": ("Travel guides and tips", "From our travel experts"),
 "/jain-yatra-tours-with-maharaj/": ("Jain yatra with Maharaj", "Pure Jain food, planned with care"),
 "/senior-citizen-tours/": ("Senior citizen tours", "Relaxed pace, full support"),
 "/customize-your-package/": ("Plan your own trip", "Choose the places, days and hotels"),
 "/tours/europe-tour-package/": ("Europe tour package", "Switzerland and Paris"),
 "/travel-agent-mulund-west-mumbai/": ("Travel agent in Mulund West", "Mumbai", "h-sealink.jpg")}
SKIP = ("/admin/", "/tools/", "/offline/")

def card(path, title, photo):
    """returns the picture's path from the site root, or None if it cannot be made here"""
    if path.startswith(SKIP): return None
    c = CARD.get(path, ())
    head = c[0] if c else re.sub(r"\s+(for Indians|from India)$", "", html.unescape(title).split(" | ")[0].split(" – ")[0]).strip()
    if path.startswith("/visa/") and path != "/visa/": sub = "Documents and guidance"
    elif path.startswith("/tours/"): sub = c[1] if c else "Customised for you and your family"
    elif path.startswith("/blog/") and path != "/blog/": sub = "Travel guide"
    else: sub = c[1] if c else ""
    photo = (c[2] if len(c) > 2 else None) or (photo if photo and "logo" not in photo else "h-wing.jpg")
    key = hashlib.md5("|".join((head, sub, photo, DESIGN)).encode()).hexdigest()[:8]
    name = (path.strip("/").replace("/", "-") or "home") + "-" + key + ".jpg"
    dst = os.path.join(OUT, name); USED.add(name)
    if not os.path.exists(dst):
        try: _draw(dst, head, sub, os.path.join(ROOT, "img", photo))
        except Exception as e:
            print("share picture not made for", path, e); USED.discard(name); return None
    return "img/og/" + name

def _draw(dst, head, sub, photo):
    from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
    W, H, S = 1200, 630, 2
    def font(size, w):
        f = ImageFont.truetype(os.path.join(ROOT, "fonts", "Lora-Variable.ttf"), size); f.set_variation_by_axes([w]); return f
    im = ImageOps.fit(Image.open(photo).convert("RGB"), (820, H), Image.LANCZOS)
    o = Image.new("RGB", (W, H), "#ffffff"); o.paste(im, (W - 820, 0))
    # white panel with a curved wine edge
    m = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(m)
    def panel(x): d.rectangle((0, 0, (x - 130) * S, H * S), fill=255); d.ellipse(((x - 900) * S, -250 * S, x * S, (H + 250) * S), fill=255)
    panel(658); o.paste("#8d2f36", (0, 0), m.resize((W, H), Image.LANCZOS))
    m.paste(0, (0, 0, W * S, H * S)); panel(646); o.paste("#fffdfb", (0, 0), m.resize((W, H), Image.LANCZOS))
    d = ImageDraw.Draw(o)
    lg = Image.open(os.path.join(ROOT, "img", "logo-512.png")).convert("RGBA").resize((168, 168), Image.LANCZOS); o.paste(lg, (56, 44), lg)
    # headline: the largest size that fits in three lines
    for size in range(68, 35, -2):
        f = font(size, 700); lines = [""]
        for w in head.split():
            t = (lines[-1] + " " + w).strip()
            if d.textlength(t, font=f) <= 510 or not lines[-1]: lines[-1] = t
            else: lines.append(w)
        if len(lines) <= 3 and max(d.textlength(x, font=f) for x in lines) <= 520: break
    y = 250
    for x in lines[:3]: d.text((58, y), x, font=f, fill="#2a2021"); y += int(size * 1.16)
    if sub:
        f2 = font(29, 500); ln = [""]
        for w in sub.split():
            t = (ln[-1] + " " + w).strip()
            if d.textlength(t, font=f2) <= 500: ln[-1] = t
            else: ln.append(w)
        y += 14
        for x in ln[:2]: d.text((60, y), x, font=f2, fill="#6a5a5b"); y += 38
    d.text((60, 556), "The Real Tours and Travels", font=font(27, 700), fill="#8d2f36")
    os.makedirs(OUT, exist_ok=True); o.save(dst, quality=84, optimize=True, progressive=True)

def clean():
    """removes pictures no page uses any more"""
    if USED and os.path.isdir(OUT):
        for x in os.listdir(OUT):
            if x not in USED: os.remove(os.path.join(OUT, x))
