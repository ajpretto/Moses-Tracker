# -*- coding: utf-8 -*-
"""
Generate the interactive Coral Gables comps map (coral-gables-comps.html)
from comps_data.py — the same single source of truth used by build_pdf.py.

The page renders a real basemap (CARTO Positron) in the viewer's browser,
overlays highlighted highways + the Metrorail line/stations, plots the 9 comps
and the subject site, lists asking rents in a table (with subject + comp-set
average rows), and has a one-click "Download PDF" button (browser print-to-PDF
captures the live map).

Run:  python3 build_html.py   ->   coral-gables-comps.html
"""
import json
import comps_data as D


def fmt(v):
    if not v:
        return "—"
    lo, hi = (v if isinstance(v, (list, tuple)) else (v, v))
    if hi is None:
        return "${:,}+".format(lo)
    if lo == hi:
        return "${:,}".format(lo)
    return "${:,}–${:,}".format(lo, hi)


def avg(key):
    vals = []
    for c in D.COMPS:
        v = c["rents"][key]
        if v:
            lo, hi = (v if isinstance(v, (list, tuple)) else (v, v))
            vals.append((lo + hi) / 2 if hi else lo)
    return "${:,}".format(round(sum(vals) / len(vals))) if vals else "—"


def build():
    payload = {"subject": D.SUBJECT, "comps": D.COMPS, "roads": D.ROADS}

    s = D.SUBJECT
    rows = (
        "<tr class='subject'>"
        "<td class='num'>★</td><td class='name'>390 Bird Road <span class='tag'>SUBJECT</span></td>"
        f"<td>{s['address']}<br><span class='sub'>Coral Gables 33146 · approved site</span></td>"
        "<td class='c'>—</td><td class='c'>10</td><td class='c'>~97</td>"
        "<td class='c'>—</td><td class='c'>—</td><td class='c'>—</td><td class='c'>—</td></tr>\n"
    )
    for c in D.COMPS:
        r = c["rents"]
        rows += (
            "<tr>"
            f"<td class='num'>{c['num']}</td>"
            f"<td class='name'>{c['name']}</td>"
            f"<td>{c['address']}<br><span class='sub'>{c['city']} {c.get('zip','')}</span></td>"
            f"<td class='c'>{c['year'] or '—'}</td>"
            f"<td class='c'>{c['stories'] or '—'}</td>"
            f"<td class='c'>{c['units'] or '—'}</td>"
            f"<td class='c'>{fmt(r['studio'])}</td><td class='c'>{fmt(r['br1'])}</td>"
            f"<td class='c'>{fmt(r['br2'])}</td><td class='c'>{fmt(r['br3'])}</td>"
            "</tr>\n"
        )
    rows += (
        "<tr class='avg'>"
        "<td></td><td class='name'>Comp-set average (asking)</td>"
        "<td class='sub'>9 communities · ~2018–2024</td><td></td><td></td><td></td>"
        f"<td class='c'>{avg('studio')}</td><td class='c'>{avg('br1')}</td>"
        f"<td class='c'>{avg('br2')}</td><td class='c'>{avg('br3')}</td></tr>\n"
    )

    html = (TEMPLATE
            .replace("/*DATA*/", json.dumps(payload))
            .replace("<!--ROWS-->", rows)
            .replace("{{TITLE}}", D.REPORT_TITLE)
            .replace("{{SUBTITLE}}", D.SUBTITLE)
            .replace("{{ASOF}}", D.AS_OF))
    with open("coral-gables-comps.html", "w") as f:
        f.write(html)
    print("wrote coral-gables-comps.html")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{TITLE}}</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; color:#1a1a2e; background:#f4f6fa; }
  header { background:linear-gradient(135deg,#16213e 0%,#0f3460 100%); color:#fff; padding:14px 22px; display:flex; align-items:center; justify-content:space-between; gap:16px; border-bottom:4px solid #e94560; }
  header h1 { font-size:19px; font-weight:800; }
  header .sub { font-size:12px; color:#aeb9d6; margin-top:3px; }
  header .right { text-align:right; display:flex; flex-direction:column; align-items:flex-end; gap:6px; }
  header .tag { font-size:12px; font-weight:700; letter-spacing:.5px; }
  header .date { font-size:11px; color:#aeb9d6; }
  .btn { background:#e94560; color:#fff; border:none; padding:9px 16px; border-radius:8px; font-size:13px; font-weight:700; cursor:pointer; }
  .btn:hover { background:#c73650; }
  .wrap { max-width:1180px; margin:0 auto; padding:18px; }
  #map { height:580px; width:100%; border-radius:10px; box-shadow:0 2px 14px rgba(15,52,96,.12); }
  .legend { background:#fff; padding:10px 12px; line-height:1.7; border-radius:8px; box-shadow:0 1px 6px rgba(0,0,0,.18); font-size:12px; }
  .legend b { color:#0f3460; }
  .legend .key { display:flex; align-items:center; gap:7px; }
  .legend .swatch { width:22px; border-top-width:4px; border-top-style:solid; display:inline-block; }
  .legend .dot { width:14px; height:14px; border-radius:50%; display:inline-block; }
  .panel { background:#fff; border-radius:10px; box-shadow:0 2px 14px rgba(15,52,96,.10); margin-top:18px; overflow:hidden; }
  .panel h2 { background:#0f3460; color:#fff; font-size:14px; padding:11px 16px; font-weight:700; }
  table { width:100%; border-collapse:collapse; font-size:12.5px; }
  th { background:#16213e; color:#fff; font-weight:700; text-align:left; padding:9px 10px; font-size:11.5px; }
  td { padding:7px 10px; border-bottom:1px solid #e6e9f0; vertical-align:middle; }
  tr:nth-child(even):not(.subject):not(.avg) td { background:#f4f6fa; }
  td.num { font-weight:800; color:#0f3460; text-align:center; width:30px; }
  td.name { font-weight:700; }
  td.c { text-align:center; white-space:nowrap; }
  td .sub { font-size:10.5px; color:#5b6473; font-weight:400; }
  tr.subject td { background:#fde7ec !important; }
  tr.subject .tag { background:#e94560; color:#fff; font-size:9px; font-weight:700; padding:1px 6px; border-radius:8px; margin-left:6px; vertical-align:middle; }
  tr.avg td { background:#e4e9f2 !important; font-weight:700; border-top:2px solid #0f3460; }
  .note { font-size:11px; color:#5b6473; padding:10px 16px; line-height:1.5; }
  .marker-pin { display:flex; align-items:center; justify-content:center; width:26px; height:26px; border-radius:50%; background:#0f3460; color:#fff; font-weight:800; font-size:13px; border:2px solid #fff; box-shadow:0 1px 4px rgba(0,0,0,.4); }
  .marker-subj { width:28px; height:28px; background:#e94560; transform:rotate(45deg); border:2px solid #fff; box-shadow:0 1px 5px rgba(0,0,0,.5); border-radius:5px; }
  .subj-tip { background:#e94560; color:#fff; border:none; font-weight:700; font-size:11px; box-shadow:0 1px 4px rgba(0,0,0,.4); }
  .subj-tip::before { border-right-color:#e94560; }
  .popup-t { font-weight:800; color:#0f3460; font-size:14px; margin-bottom:3px; }
  .popup-r { font-size:12px; line-height:1.55; }
  @media print {
    @page { size:landscape; margin:9mm; }
    body { background:#fff; }
    .btn, .leaflet-control-zoom, .leaflet-control-attribution { display:none !important; }
    .wrap { max-width:none; padding:0; }
    #map { height:455px; box-shadow:none; page-break-after:always; border-radius:0; }
    .panel { box-shadow:none; page-break-inside:avoid; margin-top:0; }
    header, th, tr.subject td, tr.avg td, td.num, .panel h2 { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
  }
</style>
</head>
<body>
<header>
  <div>
    <h1>{{TITLE}}</h1>
    <div class="sub">{{SUBTITLE}}</div>
  </div>
  <div class="right">
    <div><span class="tag">RENT COMPARABLES</span> &nbsp; <span class="date">As of {{ASOF}}</span></div>
    <button class="btn" onclick="window.print()">⤓ Download / Print PDF</button>
  </div>
</header>

<div class="wrap">
  <div id="map"></div>
  <div class="panel">
    <h2>Asking Rental Rates by Floor Plan</h2>
    <table>
      <thead><tr>
        <th>#</th><th>Property</th><th>Address</th><th>Yr</th><th>Stories</th><th>Units</th>
        <th>Studio</th><th>1 Bed</th><th>2 Bed</th><th>3 Bed</th>
      </tr></thead>
      <tbody>
        <!--ROWS-->
      </tbody>
    </table>
    <div class="note">Asking rents are advertised rates (May–Jun 2026) and exclude concessions; several communities advertise ~1 month free, so net-effective rents run below the figures shown. “+” = quoted starting rate; “—” = plan not offered / no current price isolated. Building coordinates are block-level approximations (~±150 m); street addresses are verified. Verify with leasing before underwriting.</div>
  </div>
</div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const DATA = /*DATA*/;
const map = L.map('map', { scrollWheelZoom:true });
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
  attribution:'© OpenStreetMap, © CARTO', subdomains:'abcd', maxZoom:19
}).addTo(map);

const COL = { highway:'#f08a24', arterial:'#9aa3b2', metrorail:'#138a52' };
const fmt = v => !v ? '—' : (Array.isArray(v)
  ? (v[1]==null ? '$'+v[0].toLocaleString()+'+' : (v[0]===v[1] ? '$'+v[0].toLocaleString() : '$'+v[0].toLocaleString()+'–$'+v[1].toLocaleString()))
  : '$'+v.toLocaleString());

DATA.roads.forEach(r => {
  const ll = r.points.map(p => [p[0], p[1]]);
  if (r.kind === 'highway') {
    L.polyline(ll, {color:'#fff', weight:9, opacity:.9}).addTo(map);
    L.polyline(ll, {color:COL.highway, weight:5, opacity:1}).addTo(map).bindTooltip(r.name, {sticky:true});
  } else if (r.kind === 'metrorail') {
    L.polyline(ll, {color:COL.metrorail, weight:4, dashArray:'8 6', opacity:.95}).addTo(map).bindTooltip(r.name, {sticky:true});
    (r.stations||[]).forEach(st => L.circleMarker([st.lat, st.lon],
      {radius:5, color:COL.metrorail, weight:2, fillColor:'#fff', fillOpacity:1})
      .addTo(map).bindTooltip(st.name + ' Station', {direction:'top'}));
  } else {
    L.polyline(ll, {color:COL.arterial, weight:3.5, opacity:.85}).addTo(map).bindTooltip(r.name, {sticky:true});
  }
});

const fit = [];
DATA.comps.forEach(c => {
  const icon = L.divIcon({ className:'', html:`<div class="marker-pin">${c.num}</div>`, iconSize:[26,26], iconAnchor:[13,13] });
  const r = c.rents;
  const html = `<div class="popup-t">${c.num}. ${c.name}</div><div class="popup-r">
    ${c.address}<br>${c.city} ${c.zip||''} · ${c.year||''}${c.stories? ' · '+c.stories+' stories':''}${c.units? ' · '+c.units+' units':''}<br>
    <b>Studio</b> ${fmt(r.studio)} &nbsp; <b>1BR</b> ${fmt(r.br1)}<br>
    <b>2BR</b> ${fmt(r.br2)} &nbsp; <b>3BR</b> ${fmt(r.br3)}${c.avg_psf? '<br><b>Avg</b> ~$'+c.avg_psf.toFixed(2)+'/SF':''}
    ${c.note? '<br><span style="color:#5b6473">'+c.note+'</span>':''}</div>`;
  L.marker([c.lat, c.lon], {icon}).addTo(map).bindPopup(html, {maxWidth:280});
  fit.push([c.lat, c.lon]);
});

const subjIcon = L.divIcon({ className:'', html:'<div class="marker-subj"></div>', iconSize:[28,28], iconAnchor:[14,14] });
L.marker([DATA.subject.lat, DATA.subject.lon], {icon:subjIcon, zIndexOffset:1000}).addTo(map)
  .bindPopup(`<div class="popup-t" style="color:#e94560">★ ${DATA.subject.name}</div><div class="popup-r">${DATA.subject.note}</div>`)
  .bindTooltip('SUBJECT · 390 Bird Rd', {permanent:true, direction:'right', className:'subj-tip', offset:[12,0]});
fit.push([DATA.subject.lat, DATA.subject.lon]);

map.fitBounds(L.latLngBounds(fit).pad(0.18));

const legend = L.control({position:'bottomright'});
legend.onAdd = function() {
  const d = L.DomUtil.create('div', 'legend');
  d.innerHTML = `<b>Legend</b><br>
    <div class="key"><span class="marker-subj" style="width:13px;height:13px;border-width:2px"></span> Subject site (390 Bird Rd)</div>
    <div class="key"><span class="dot" style="background:#0f3460"></span> Rent comparable (see table)</div>
    <div class="key"><span class="swatch" style="border-top-color:#f08a24"></span> Highway / expressway</div>
    <div class="key"><span class="swatch" style="border-top-color:#9aa3b2"></span> Major arterial</div>
    <div class="key"><span class="swatch" style="border-top-color:#138a52;border-top-style:dashed"></span> Metrorail + station</div>`;
  return d;
};
legend.addTo(map);
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
