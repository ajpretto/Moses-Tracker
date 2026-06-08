# -*- coding: utf-8 -*-
"""
Render a professional, print-ready PDF comps packet for the Coral Gables
site evaluation.
  Page 1 = locator map (subject + 9 comps + highlighted transportation)
  Page 2 = rent-comparable table (asking rents by floor plan)
  Page 3 = notes, methodology & sources

Run:  python3 build_pdf.py     ->  Coral-Gables-Comps-Map.pdf
"""
import math
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Table, TableStyle, Paragraph, Frame
from reportlab.pdfgen import canvas

import comps_data as D

PAGE = landscape(letter)            # 792 x 612 pt
PW, PH = PAGE
MARGIN = 0.5 * inch

NAVY = colors.HexColor("#0f3460")
RED = colors.HexColor("#e94560")
INK = colors.HexColor("#1a1a2e")
SLATE = colors.HexColor("#5b6473")
LINE = colors.HexColor("#d7dbe3")
PANEL = colors.HexColor("#eef2f7")
HWY = colors.HexColor("#f08a24")
ART = colors.HexColor("#9aa3b2")
RAIL = colors.HexColor("#138a52")
COMP = colors.HexColor("#0f3460")
SUBJ = colors.HexColor("#e94560")

# On-map label anchor points (lat, lon) chosen in open space within the frame.
ROAD_LABELS = {
    "US-1 / South Dixie Hwy": (25.7250, -80.2660),
    "Bird Rd (SW 40 St)": (25.7345, -80.2820),
    "Le Jeune Rd (SW 42 Av)": (25.7268, -80.2620),
    "Ponce de Leon Blvd": (25.7430, -80.2675),
    "Coral Way (SW 22 St)": (25.7560, -80.2730),
}


# ---- projection ------------------------------------------------------------
class Projector:
    """Equirectangular fit of a lat/lon bbox into a pixel rect (keeps aspect)."""
    def __init__(self, pts, x0, y0, w, h, pad=0.16):
        lats = [p[0] for p in pts]; lons = [p[1] for p in pts]
        self.k = math.cos(math.radians(sum(lats) / len(lats)))
        minx, maxx = min(lons) * self.k, max(lons) * self.k
        miny, maxy = min(lats), max(lats)
        dx = (maxx - minx) or 1e-6; dy = (maxy - miny) or 1e-6
        minx -= dx * pad; maxx += dx * pad
        miny -= dy * pad; maxy += dy * pad
        dx = maxx - minx; dy = maxy - miny
        self.scale = min(w / dx, h / dy)
        self.ox = x0 + (w - dx * self.scale) / 2.0
        self.oy = y0 + (h - dy * self.scale) / 2.0
        self.minx, self.miny = minx, miny

    def xy(self, lat, lon):
        return (self.ox + (lon * self.k - self.minx) * self.scale,
                self.oy + (lat - self.miny) * self.scale)


# ---- primitives ------------------------------------------------------------
def polyline(c, proj, pts, color, width, dash=None):
    c.setStrokeColor(color); c.setLineWidth(width); c.setLineCap(1); c.setLineJoin(1)
    if dash: c.setDash(dash)
    p = c.beginPath()
    x, y = proj.xy(*pts[0]); p.moveTo(x, y)
    for lat, lon in pts[1:]:
        p.lineTo(*proj.xy(lat, lon))
    c.drawPath(p, stroke=1, fill=0); c.setDash()


def text(c, x, y, s, size=7, color=INK, anchor="start", bold=False, font=None):
    c.setFillColor(color)
    c.setFont(font or ("Helvetica-Bold" if bold else "Helvetica"), size)
    (c.drawCentredString if anchor == "middle" else
     c.drawRightString if anchor == "end" else c.drawString)(x, y, s)


def chip(c, x, y, s, size=6.2, color=INK, anchor="middle"):
    """Text with a white rounded halo for legibility over the map."""
    w = c.stringWidth(s, "Helvetica-Bold", size)
    bx = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
    c.setFillColor(colors.white); c.setStrokeColor(colors.white)
    c.roundRect(bx - 2.5, y - 2.5, w + 5, 10, 2.5, stroke=0, fill=1)
    text(c, x, y, s, size=size, color=color, anchor=anchor, bold=True)


def marker(c, x, y, num, color, r=8.5):
    c.setFillColor(color); c.setStrokeColor(colors.white); c.setLineWidth(1.4)
    c.circle(x, y, r, stroke=1, fill=1)
    text(c, x, y - 2.7, str(num), size=8.5, color=colors.white, anchor="middle", bold=True)


def subject_marker(c, x, y, r=10):
    c.setFillColor(SUBJ); c.setStrokeColor(colors.white); c.setLineWidth(1.6)
    p = c.beginPath()
    p.moveTo(x, y + r); p.lineTo(x + r, y); p.lineTo(x, y - r); p.lineTo(x - r, y); p.close()
    c.drawPath(p, stroke=1, fill=1)
    text(c, x, y - 3.2, "*", size=13, color=colors.white, anchor="middle", bold=True)


# ---- header ----------------------------------------------------------------
def header(c, subtitle):
    c.setFillColor(NAVY); c.rect(0, PH - 56, PW, 56, stroke=0, fill=1)
    c.setFillColor(RED); c.rect(0, PH - 60, PW, 4, stroke=0, fill=1)
    text(c, MARGIN, PH - 31, D.REPORT_TITLE, size=16, color=colors.white, bold=True)
    text(c, MARGIN, PH - 47, subtitle, size=9, color=colors.HexColor("#aeb9d6"))
    text(c, PW - MARGIN, PH - 30, "RENT COMPARABLES", size=9, color=colors.white, anchor="end", bold=True)
    text(c, PW - MARGIN, PH - 44, "As of " + D.AS_OF, size=8, color=colors.HexColor("#aeb9d6"), anchor="end")


# ---- page 1: map -----------------------------------------------------------
def map_page(c):
    header(c, D.SUBTITLE)
    mx, my = MARGIN, MARGIN
    mw = PW - 2 * MARGIN - 2.35 * inch
    mh = PH - 60 - MARGIN - 6
    c.setFillColor(PANEL); c.setStrokeColor(LINE); c.setLineWidth(1)
    c.roundRect(mx, my, mw, mh, 6, stroke=1, fill=1)

    # frame the comps + subject (not the distant expressways)
    core = [(D.SUBJECT["lat"], D.SUBJECT["lon"])] + [(c["lat"], c["lon"]) for c in D.COMPS]
    ix, iy, iw, ih = mx + 8, my + 8, mw - 16, mh - 16
    proj = Projector(core, ix, iy, iw, ih, pad=0.18)

    c.saveState()                       # clip everything to the panel interior
    cp = c.beginPath(); cp.roundRect(mx + 2, my + 2, mw - 4, mh - 4, 5); c.clipPath(cp, stroke=0, fill=0)

    for r in [r for r in D.ROADS if r["kind"] == "arterial"]:
        polyline(c, proj, r["points"], ART, 2.4)
    for r in [r for r in D.ROADS if r["kind"] == "highway"]:
        polyline(c, proj, r["points"], colors.white, 6.5)
        polyline(c, proj, r["points"], HWY, 3.8)
    for r in [r for r in D.ROADS if r["kind"] == "metrorail"]:
        polyline(c, proj, r["points"], RAIL, 2.4, dash=[5, 3])
        for s in r.get("stations", []):
            x, y = proj.xy(s["lat"], s["lon"])
            c.setFillColor(colors.white); c.setStrokeColor(RAIL); c.setLineWidth(1.6)
            c.circle(x, y, 3.2, stroke=1, fill=1)

    # labels first, then markers on top so no marker is ever occluded
    for r in D.ROADS:
        if r["name"] in ROAD_LABELS:
            lx, ly = proj.xy(*ROAD_LABELS[r["name"]])
            col = HWY if r["kind"] == "highway" else SLATE
            chip(c, lx, ly, r["name"], color=col)
    for s in D.ROADS[-1].get("stations", []):     # metrorail station names
        x, y = proj.xy(s["lat"], s["lon"])
        if ix - 6 < x < ix + iw + 6 and iy - 6 < y < iy + ih + 6:
            chip(c, x + 6 + c.stringWidth(s["name"], "Helvetica-Bold", 5.8) / 2, y - 9, s["name"], size=5.8, color=RAIL)

    # directional pointers to the expressways that sit off-frame (west / SW)
    text(c, ix + 6, iy + ih * 0.52, "<- SR-826 Palmetto Expwy  (~2.5 mi W)", size=6.8, color=HWY, bold=True)
    text(c, ix + 6, iy + 26, "<- SR-874 Don Shula Expwy  (~3 mi SW)", size=6.8, color=HWY, bold=True)

    for cd in D.COMPS:
        marker(c, *proj.xy(cd["lat"], cd["lon"]), cd["num"], COMP)
    sx, sy = proj.xy(D.SUBJECT["lat"], D.SUBJECT["lon"])
    subject_marker(c, sx, sy)
    slabel = "SUBJECT: 390 BIRD RD"
    chip(c, sx - 13 - c.stringWidth(slabel, "Helvetica-Bold", 6.6) / 2, sy - 1, slabel, size=6.6, color=SUBJ)
    c.restoreState()

    # north arrow + scale bar
    nax, nay = mx + mw - 22, my + mh - 30
    c.setFillColor(INK)
    p = c.beginPath(); p.moveTo(nax, nay + 12); p.lineTo(nax - 5, nay - 6); p.lineTo(nax, nay - 2); p.lineTo(nax + 5, nay - 6); p.close()
    c.drawPath(p, stroke=0, fill=1)
    text(c, nax, nay + 15, "N", size=7, color=INK, anchor="middle", bold=True)
    bar = (1.0 / 69.0) * proj.scale     # 1 mile
    bx, by = mx + 16, my + 16
    c.setStrokeColor(INK); c.setLineWidth(2); c.setLineCap(0)
    c.line(bx, by, bx + bar, by); c.line(bx, by - 3, bx, by + 3); c.line(bx + bar, by - 3, bx + bar, by + 3)
    text(c, bx + bar / 2, by + 5, "1 mile", size=6, color=INK, anchor="middle")

    map_legend(c, mx + mw + 12, my, 2.2 * inch, mh)


def map_legend(c, x, y, w, h):
    c.setFillColor(colors.white); c.setStrokeColor(LINE); c.setLineWidth(1)
    c.roundRect(x, y, w, h, 6, stroke=1, fill=1)
    cy = y + h - 18
    text(c, x + 12, cy, "LEGEND", size=9.5, color=NAVY, bold=True); cy -= 18
    subject_marker(c, x + 17, cy + 2, r=7)
    text(c, x + 31, cy - 1, "Subject site (390 Bird Rd)", size=7.2, color=INK, bold=True); cy -= 19
    c.setFillColor(COMP); c.setStrokeColor(colors.white); c.setLineWidth(1.2)
    c.circle(x + 17, cy + 2, 6.5, stroke=1, fill=1)
    text(c, x + 17, cy - 0.5, "#", size=7.5, color=colors.white, anchor="middle", bold=True)
    text(c, x + 31, cy - 1, "Rent comparable", size=7.2, color=INK, bold=True); cy -= 17
    for txt, col, dash, wdt in [("Highway / expressway", HWY, None, 3.6),
                                ("Major arterial", ART, None, 2.6),
                                ("Metrorail + station", RAIL, [4, 2], 2.6)]:
        c.setStrokeColor(col); c.setLineWidth(wdt); c.setLineCap(1)
        if dash: c.setDash(dash)
        c.line(x + 11, cy, x + 26, cy); c.setDash()
        text(c, x + 31, cy - 2.5, txt, size=7.2, color=INK); cy -= 15
    cy -= 4
    c.setStrokeColor(LINE); c.line(x + 12, cy, x + w - 12, cy); cy -= 13
    text(c, x + 12, cy, "COMPARABLES", size=8.5, color=NAVY, bold=True); cy -= 14
    for cd in D.COMPS:
        text(c, x + 12, cy, "%d   %s" % (cd["num"], cd["name"]), size=7, color=INK)
        cy -= 12.5
    text(c, x + 12, y + 11, "Asking rents -> page 2", size=6.4, color=SLATE)


# ---- page 2: table ---------------------------------------------------------
def fmt_rent(v):
    if not v:
        return "--"
    lo, hi = (v if isinstance(v, (list, tuple)) else (v, v))
    if hi is None:
        return "$%s+" % f"{lo:,}"
    if lo == hi:
        return "$%s" % f"{lo:,}"
    return "$%s-$%s" % (f"{lo:,}", f"{hi:,}")


def avg_asking(key):
    vals = []
    for c in D.COMPS:
        v = c["rents"][key]
        if v:
            lo, hi = (v if isinstance(v, (list, tuple)) else (v, v))
            vals.append((lo + hi) / 2 if hi else lo)
    return round(sum(vals) / len(vals)) if vals else None


def table_page(c):
    header(c, "Asking rental rates by floor plan")
    styles = getSampleStyleSheet()
    cell = ParagraphStyle("c", parent=styles["Normal"], fontName="Helvetica", fontSize=7.6, leading=9.4, textColor=INK)
    cb = ParagraphStyle("cb", parent=cell, fontName="Helvetica-Bold")
    sub = ParagraphStyle("s", parent=cell, fontSize=7.0, textColor=SLATE, leading=8.6)
    head = ParagraphStyle("h", parent=cell, fontName="Helvetica-Bold", fontSize=7.4, textColor=colors.white, leading=8.8)

    def P(t, s=cell): return Paragraph(str(t), s)

    def addr(c_):
        return "%s<br/><font size=6 color='#5b6473'>%s %s</font>" % (c_["address"], c_["city"], c_.get("zip", ""))

    cols = ["#", "Property", "Address", "Yr", "Stories", "Units", "Studio", "1 Bed", "2 Bed", "3 Bed"]
    data = [[P(h, head) for h in cols]]
    # subject reference row
    s = D.SUBJECT
    data.append([P("★", cb), P("390 Bird Road <b>(SUBJECT)</b>", cb),
                 P("%s<br/><font size=6 color='#5b6473'>Coral Gables 33146 - approved site</font>" % s["address"]),
                 P("--"), P("10", cb), P("~97", cb), P("--"), P("--"), P("--"), P("--")])
    for cd in D.COMPS:
        r = cd["rents"]
        data.append([P(cd["num"], cb), P(cd["name"], cb), P(addr(cd)),
                     P(cd["year"] or "--"), P(cd["stories"] or "--"), P(cd["units"] or "--"),
                     P(fmt_rent(r["studio"])), P(fmt_rent(r["br1"])), P(fmt_rent(r["br2"])), P(fmt_rent(r["br3"]))])
    # comp-set average row
    data.append([P(""), P("Comp-set average (asking)", cb), P("9 communities, ~2018-2024", sub),
                 P(""), P(""), P(""),
                 P(fmt_rent(avg_asking("studio")), cb), P(fmt_rent(avg_asking("br1")), cb),
                 P(fmt_rent(avg_asking("br2")), cb), P(fmt_rent(avg_asking("br3")), cb)])

    widths = [w * inch for w in [0.3, 1.45, 2.05, 0.4, 0.55, 0.5, 1.0, 1.0, 1.0, 1.0]]
    t = Table(data, colWidths=widths, repeatRows=1)
    nrows = len(data)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#fde7ec")),    # subject row
        ("BACKGROUND", (0, nrows - 1), (-1, nrows - 1), colors.HexColor("#e4e9f2")),  # average row
        ("ROWBACKGROUNDS", (0, 2), (-1, nrows - 2), [colors.white, PANEL]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("LINEABOVE", (0, nrows - 1), (-1, nrows - 1), 0.8, NAVY),
        ("BOX", (0, 0), (-1, -1), 0.8, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (6, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (3, 0), (5, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    _, th = t.wrapOn(c, PW - 2 * MARGIN, PH)
    t.drawOn(c, MARGIN, PH - 84 - th)

    yb = PH - 100 - th
    for i, ln in enumerate([
        "Asking rents are advertised rates (May-Jun 2026) and exclude concessions; several communities advertise ~1 month free, so net-effective rents run below the figures shown.",
        '"+" denotes a quoted starting rate; "--" means the plan is not offered or no current price was isolated. Verify with leasing before underwriting.',
    ]):
        text(c, MARGIN, yb - i * 12, ln, size=7.6, color=SLATE)


# ---- page 3: notes ---------------------------------------------------------
def notes_page(c):
    header(c, "Notes, methodology & sources")
    styles = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=styles["Normal"], fontName="Helvetica", fontSize=8.6, leading=12.5, textColor=INK)
    bullet = ParagraphStyle("bu", parent=body, leftIndent=10, bulletIndent=0, spaceAfter=2)
    hd = ParagraphStyle("h", parent=body, fontName="Helvetica-Bold", fontSize=10.5, textColor=NAVY, spaceBefore=10, spaceAfter=4)
    small = ParagraphStyle("sm", parent=body, fontSize=7.4, leading=10, textColor=SLATE)

    flow = []
    flow.append(Paragraph("How to read this packet", hd))
    for t in [
        "<b>Subject site (390 Bird Road)</b> sits at Bird Road x Le Jeune Road on the east edge of downtown Coral Gables, next to The Shops at Merrick Park (Miami-Dade parcel 03-4120-017-0010, ~21,670 sf). It is an approved ~10-story, ~97-unit mixed-use development site.",
        "<b>Comp set:</b> nine Class A communities (delivered ~2018-2024) along the US-1 / Metrorail corridor and downtown Coral Gables - the most directly competitive new luxury product to a 10-story Class A building on-site.",
        "<b>Rents</b> are advertised asking rates gathered in May-June 2026 from the property websites and listing aggregators (Apartments.com, Zillow, Rent.com, RentCafe). They exclude concessions; several communities advertise ~1 month free, so net-effective rents are lower.",
        "<b>The Reserve at the Plaza</b> and <b>The Residences at Thesis</b> price well above the set (Plaza Coral Gables luxury / UM-frontage, hotel-integrated). <b>Core at Link</b> and <b>Avalon Merrick Park</b> anchor the lower end. Treat the high comps as the ceiling rather than like-for-like.",
    ]:
        flow.append(Paragraph("&bull; " + t, bullet))

    flow.append(Paragraph("Data quality &amp; mapping note", hd))
    for t in [
        "Building <b>addresses are verified</b> and are the authoritative field for visiting each site. Marker <b>coordinates are block-level approximations</b> (~+/-150 m) anchored to verified addresses and Metrorail station locations - suitable for a locator map, not survey-grade. Re-confirm any point in Google Maps before relying on it.",
        "The two distant expressways (SR-826 Palmetto, SR-874 Don Shula) lie 2-3 miles west/southwest of the comp cluster and are shown as directional pointers so the comparables stay legible.",
    ]:
        flow.append(Paragraph("&bull; " + t, bullet))

    flow.append(Paragraph("Sources", hd))
    flow.append(Paragraph(
        "Property &amp; rent data: Apartments.com, Zillow, Rent.com, RentCafe, ApartmentHomeLiving and each property website "
        "(cascadeatlink.com, coreatlink.com, thereserveattheplaza.com, avaloncommunities.com, grovecentralresidences.com, "
        "gables.com, blumecoralgables.com, thesisresidencesmiami.com, mbstationmiami.com). "
        "Site &amp; geography: LoopNet, Berkadia, Mattoni Group, FloridaYIMBY, Miami-Dade GIS / Open Data Hub, FDOT, and Wikipedia "
        "(Metrorail station &amp; state-road articles). Compiled June 2026.", small))

    Frame(MARGIN, MARGIN, PW - 2 * MARGIN, PH - 64 - MARGIN, showBoundary=0).addFromList(flow, c)


def build(out="Coral-Gables-Comps-Map.pdf"):
    c = canvas.Canvas(out, pagesize=PAGE)
    c.setTitle(D.REPORT_TITLE); c.setAuthor("Site evaluation")
    map_page(c); c.showPage()
    table_page(c); c.showPage()
    notes_page(c); c.showPage()
    c.save()
    print("wrote", out)


if __name__ == "__main__":
    build()
