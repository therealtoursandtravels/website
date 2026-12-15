"""PDF itineraries for the ready holiday packages, on company letterhead.
Run: python3 pkpdf.py  ->  itineraries/<id>.pdf  (needs reportlab; uses img/logo-permanent.png)"""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("S", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("SB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("SR", FD + "DejaVuSerif-Bold.ttf"))
RED = colors.HexColor("#B3121A"); INK = colors.HexColor("#222222"); MUTED = colors.HexColor("#666666"); LINE = colors.HexColor("#e6e6e6"); SOFT = colors.HexColor("#f7f4f4")
LOGO = os.path.join(HERE, "img", "logo-permanent.png")
ADDR = "204, B10, Rachana Building, Govardhan Nagar, L.B.S. Marg, Mulund West, Mumbai – 400080"
CONTACT = "+91 98431 21212  ·  enquiry@therealtoursandtravels.com  ·  www.therealtoursandtravels.com  ·  @therealtoursandtravels"

st = lambda n, **k: ParagraphStyle(n, fontName=k.pop("f", "S"), fontSize=k.pop("s", 10), leading=k.pop("l", 14), textColor=k.pop("c", INK), **k)
H1 = st("h1", f="SR", s=20, l=25); H2 = st("h2", f="SB", s=11.5, l=16, c=RED, spaceBefore=10, spaceAfter=4)
P = st("p"); SM = st("sm", s=8.5, l=12, c=MUTED); B = st("b", f="SB")


def letterhead(c, doc):
    W, H = A4
    c.saveState()
    c.drawImage(LOGO, 16 * mm, H - 38 * mm, 24 * mm, 24 * mm, mask="auto")
    c.setFillColor(RED); c.setFont("SR", 17); c.drawString(44 * mm, H - 22 * mm, "THE REAL TOURS AND TRAVELS")
    c.setFillColor(MUTED); c.setFont("S", 9); c.drawString(44 * mm, H - 28 * mm, "45 Years of Trust. Generations of Memories.  ·  Crafting Journeys Since 1981")
    c.setFont("S", 8); c.drawString(44 * mm, H - 33 * mm, ADDR)
    c.setStrokeColor(RED); c.setLineWidth(1.2); c.line(16 * mm, H - 42 * mm, W - 16 * mm, H - 42 * mm)
    c.setStrokeColor(LINE); c.setLineWidth(.6); c.line(16 * mm, 18 * mm, W - 16 * mm, 18 * mm)
    c.setFillColor(MUTED); c.setFont("S", 7.5)
    c.drawCentredString(W / 2, 13 * mm, CONTACT)
    c.drawRightString(W - 16 * mm, 8 * mm, f"Page {doc.page}")
    c.restoreState()


def build(p, out):
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=48 * mm, bottomMargin=24 * mm,
                          title=f"{p['name']} – Itinerary", author="The Real Tours and Travels")
    doc.addPageTemplates([PageTemplate(frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=letterhead)])
    n = p["nights"]; d = n + 1
    s = [Paragraph(p["name"], H1), Paragraph(f"{n} Nights / {d} Days  ·  {p['route']}", st("r", c=MUTED, s=10.5)), Spacer(1, 8)]
    facts = [["Hotel category", p["hotel"]], ["Meals", p["meals"]], ["Sightseeing", p["sightseeing"]], ["Transfers", p["transfers"]],
             ["Flights", "Included" if p.get("flights") else "Not included – we can book them for you"],
             ["Price", "Starting from ₹{:,} per person, twin sharing".format(p["price"]) if p.get("price") else "On request – shared with your quotation"]]
    t = Table([[Paragraph(a, B), Paragraph(b, P)] for a, b in facts], colWidths=[38 * mm, doc.width - 38 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), SOFT), ("GRID", (0, 0), (-1, -1), .5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    s += [t, Paragraph("Day-wise itinerary", H2)]
    for i, line in enumerate(p["itinerary"], 1):
        s.append(KeepTogether(Table([[Paragraph(f"Day {i}", st("d", f="SB", c=RED)), Paragraph(line, P)]], colWidths=[18 * mm, doc.width - 18 * mm],
                                    style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .4, LINE), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)])))
    s.append(Paragraph("Highlights", H2)); s += [Paragraph("•  " + x, P) for x in p["highlights"]]
    s.append(Paragraph("Inclusions", H2)); s += [Paragraph("✓  " + x, P) for x in p["inc"]]
    s.append(Paragraph("Exclusions", H2)); s += [Paragraph("✗  " + x, P) for x in p["exc"]]
    s += [Spacer(1, 10), Paragraph("Notes: Itinerary order may change with weather, flight timings and local conditions. Final price depends on travel dates, "
                                        "hotel availability and flights, and is confirmed by our team before you pay. GST and TCS as applicable. "
                                        "Cancellation & refund policy: www.therealtoursandtravels.com/cancellation-refund-policy/", SM)]
    doc.build(s)


def main():
    pk = json.load(open(os.path.join(HERE, "packages.json")))["packages"]
    od = os.path.join(HERE, "itineraries"); os.makedirs(od, exist_ok=True)
    for p in pk:
        build(p, os.path.join(od, p["id"] + ".pdf"))
    print("built", len(pk), "itinerary PDFs")


if __name__ == "__main__":
    main()
