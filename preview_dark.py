# -*- coding: utf-8 -*-
"""Static dark-theme preview of coral-gables-comps.html (markers, overlays,
chrome) for review without a browser. The live page renders the same elements
over a real CARTO dark street basemap."""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import comps_data as D
from build_html import tier_of, TIERS, fmt, avg

BG, MAP_BG, HEAD1, HEAD2 = "#1a1a2e", "#0e1322", "#16213e", "#0f3460"
RED, MUT = "#e94560", "#8892b0"
HWY, ART, RAIL = "#f08a24", "#9aa3b2", "#138a52"

pts = [(D.SUBJECT["lat"], D.SUBJECT["lon"])] + [(c["lat"], c["lon"]) for c in D.COMPS]
lat0 = sum(p[0] for p in pts) / len(pts)
k = math.cos(math.radians(lat0))
X = lambda lon: lon * k
xs = [X(p[1]) for p in pts]; ys = [p[0] for p in pts]
padx = (max(xs) - min(xs)) * 0.16; pady = (max(ys) - min(ys)) * 0.16
x0, x1 = min(xs) - padx, max(xs) + padx
y0, y1 = min(ys) - pady, max(ys) + pady

fig = plt.figure(figsize=(13, 8.2), dpi=115, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 0.855]); ax.set_facecolor(MAP_BG)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.axis("off")

def line(pp, color, lw, ls="-", z=2, alpha=1):
    ax.plot([X(p[1]) for p in pp], [p[0] for p in pp], color=color, lw=lw, ls=ls,
            solid_capstyle="round", zorder=z, alpha=alpha)

for r in D.ROADS:
    if r["kind"] == "arterial":
        line(r["points"], ART, 2.4, z=2, alpha=.7)
for r in D.ROADS:
    if r["kind"] == "highway":
        line(r["points"], "#000000", 7, z=3, alpha=.5); line(r["points"], HWY, 4, z=4)
for r in D.ROADS:
    if r["kind"] == "metrorail":
        line(r["points"], RAIL, 3.3, ls=(0, (6, 4)), z=5)
        for s in r.get("stations", []):
            if x0 < X(s["lon"]) < x1 and y0 < s["lat"] < y1:
                ax.scatter(X(s["lon"]), s["lat"], s=46, c="white", edgecolors=RAIL, linewidths=2, zorder=6)
                ax.text(X(s["lon"]) + (x1-x0)*0.006, s["lat"], s["name"], color=RAIL, fontsize=7.5,
                        fontweight="bold", va="center", zorder=6)

# comp markers (colored by rent tier) + subject star
for c in D.COMPS:
    col = TIERS[tier_of(c)]["color"]
    ax.scatter(X(c["lon"]), c["lat"], s=340, c=col, edgecolors="white", linewidths=2, zorder=8)
    ax.text(X(c["lon"]), c["lat"], str(c["num"]), color="white", fontsize=11, fontweight="bold",
            ha="center", va="center", zorder=9)
sx, sy = X(D.SUBJECT["lon"]), D.SUBJECT["lat"]
ax.scatter(sx, sy, s=1500, c=RED, alpha=.20, edgecolors="none", zorder=7)
ax.scatter(sx, sy, s=560, marker="*", c=RED, edgecolors="white", linewidths=1.6, zorder=10)
ax.annotate("SUBJECT · 390 Bird Rd", (sx, sy), xytext=(0, 16), textcoords="offset points",
            color="white", fontsize=9, fontweight="bold", ha="center", va="bottom", zorder=11,
            bbox=dict(boxstyle="round,pad=0.3", fc=RED, ec="none"))

# legend (compact, bottom-right corner — matches Leaflet position:'bottomright')
leg = ["Rent comps", ("★", RED, "Subject site (390 Bird Rd)"),
       ("●", RED, "Premium  ·  2BR $5k+"), ("●", "#ffa502", "Upper  ·  2BR $4–5k"),
       ("●", "#2e86ff", "Core  ·  2BR <$4k"), "Transit",
       ("—", HWY, "Highway / expwy"), ("—", ART, "Major arterial"), ("—", RAIL, "Metrorail + station")]
dy = 0.040
ax.add_patch(FancyBboxPatch((0.762, 0.035), 0.232, 0.40, transform=ax.transAxes,
             boxstyle="round,pad=0.012", fc="#16213e", ec="#2b365c", alpha=.94, zorder=12))
yy = 0.40
for item in leg:
    if isinstance(item, str):
        ax.text(0.776, yy, item.upper(), transform=ax.transAxes, color=RED, fontsize=8,
                fontweight="bold", va="top", zorder=13); yy -= dy*0.95
    else:
        sym, col, lab = item
        ax.text(0.783, yy, sym, transform=ax.transAxes, color=col, fontsize=12,
                fontweight="bold", va="top", ha="center", zorder=13)
        ax.text(0.818, yy, lab, transform=ax.transAxes, color="#cdd5e6", fontsize=7.8,
                va="top", zorder=13); yy -= dy

# ── chrome: header band, buttons, filter chips, stats bar (figure coords) ──
def fbox(x, y, w, h, fc, ec="none", r=0.02, z=20, alpha=1):
    fig.add_artist(FancyBboxPatch((x, y), w, h, transform=fig.transFigure,
        boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=1, zorder=z, alpha=alpha,
        mutation_aspect=0.5))

fig.add_artist(plt.Rectangle((0, 0.905), 1, 0.095, transform=fig.transFigure, fc=HEAD2, zorder=20))
fig.add_artist(plt.Rectangle((0, 0.901), 1, 0.004, transform=fig.transFigure, fc=RED, zorder=21))
fig.text(0.012, 0.958, "Coral Gables Class A — Rent Comps", color=RED, fontsize=17, fontweight="bold", zorder=22)
fig.text(0.012, 0.923, "Prepared for site evaluation: 390 Bird Road, Coral Gables, FL · as of June 2026",
         color="#aeb9d6", fontsize=9.5, zorder=22)
# header buttons
fbox(0.74, 0.925, 0.105, 0.045, "#1a1a2e", ec="#34406b", r=0.02, z=22)
fig.text(0.7925, 0.947, "PDF Packet", color="#aeb9d6", fontsize=9, ha="center", va="center", zorder=23)
fbox(0.86, 0.925, 0.092, 0.045, RED, r=0.02, z=22)
fig.text(0.906, 0.947, "Track Me", color="white", fontsize=9, fontweight="bold", ha="center", va="center", zorder=23)

# filter chips row
fig.add_artist(plt.Rectangle((0, 0.855), 1, 0.05, transform=fig.transFigure, fc=HEAD1, zorder=20))
chips = [("All comps", RED, "white", True), ("● Premium", "#1a1a2e", "#cdd5e6", False),
         ("● Upper", "#1a1a2e", "#cdd5e6", False), ("● Core", "#1a1a2e", "#cdd5e6", False),
         ("Transportation", RAIL, "white", True)]
cx = 0.012
for label, fc, tc, active in chips:
    w = 0.018 + 0.0075 * len(label)
    fbox(cx, 0.864, w, 0.032, fc, ec=("none" if active else "#333"), r=0.016, z=21)
    # color swatch for tier chips
    fig.text(cx + w/2, 0.880, label, color=tc, fontsize=8.5, ha="center", va="center",
             fontweight=("bold" if active else "normal"), zorder=22)
    cx += w + 0.008

# stats bar
fbox(0.30, 0.018, 0.40, 0.042, "#16213e", ec="#2b365c", r=0.02, z=20, alpha=.96)
fig.text(0.50, 0.039,
         f"Comps shown: 9   •   Avg 2BR asking: {avg('br2')}   •   All tiers",
         color="#cdd5e6", fontsize=9.5, ha="center", va="center", zorder=22)
fig.text(0.50, 0.005, "Style preview — the live coral-gables-comps.html renders these over a real CARTO dark street basemap (zoom / tap markers / Track Me)",
         color="#5b6488", fontsize=7.5, ha="center", zorder=22)

fig.savefig("/tmp/dark_preview.png", facecolor=BG)
print("wrote /tmp/dark_preview.png")
