# -*- coding: utf-8 -*-
"""
Generate the interactive Coral Gables comps map (coral-gables-comps.html)
from comps_data.py — same single source of truth used by build_pdf.py.

Styled to match the repo's Robert Moses landmarks map: dark full-screen
Leaflet map, scrollable filter chips, rich popups, a "Track Me" geolocator
that surfaces the NEAREST comp (handy when driving the site), highlighted
transportation overlays, a stats bar and a legend. A dark rent table sits
below the map, and the header "PDF Packet" button opens the print-ready
Coral-Gables-Comps-Map.pdf.

Run:  python3 build_html.py   ->   coral-gables-comps.html
"""
import json
import comps_data as D

# Rent tiers keyed off the 2-bedroom asking rate (the cleanest spine for a
# Class A comp set). Drives marker color + the filter chips.
TIERS = {
    "premium": {"color": "#e94560", "label": "Premium ($5k+ 2BR)"},
    "upper":   {"color": "#ffa502", "label": "Upper ($4–5k 2BR)"},
    "core":    {"color": "#2e86ff", "label": "Core (<$4k 2BR)"},
}


def br2_mid(c):
    v = c["rents"]["br2"]
    if not v:
        return None
    lo, hi = (v if isinstance(v, (list, tuple)) else (v, v))
    return (lo + hi) / 2 if hi else lo


def tier_of(c):
    m = br2_mid(c)
    if m is None:
        return "core"
    return "premium" if m >= 5000 else ("upper" if m >= 4000 else "core")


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
    comps = []
    for c in D.COMPS:
        cc = dict(c)
        cc["tier"] = tier_of(c)
        comps.append(cc)
    payload = {"subject": D.SUBJECT, "comps": comps, "roads": D.ROADS, "tiers": TIERS}

    s = D.SUBJECT
    rows = (
        "<tr class='subject'>"
        "<td class='num'>★</td><td class='name'>390 Bird Road <span class='pill'>SUBJECT</span></td>"
        f"<td>{s['address']}<br><span class='sub'>Coral Gables 33146 · approved site</span></td>"
        "<td class='c'>—</td><td class='c'>10</td><td class='c'>~97</td>"
        "<td class='c'>—</td><td class='c'>—</td><td class='c'>—</td><td class='c'>—</td></tr>\n"
    )
    for c in comps:
        r = c["rents"]
        dot = TIERS[c["tier"]]["color"]
        rows += (
            "<tr>"
            f"<td class='num'><span class='cdot' style='background:{dot}'>{c['num']}</span></td>"
            f"<td class='name'>{c['name']}</td>"
            f"<td>{c['address']}<br><span class='sub'>{c['city']} {c.get('zip','')}</span></td>"
            f"<td class='c'>{c['year'] or '—'}</td><td class='c'>{c['stories'] or '—'}</td><td class='c'>{c['units'] or '—'}</td>"
            f"<td class='c'>{fmt(r['studio'])}</td><td class='c'>{fmt(r['br1'])}</td>"
            f"<td class='c'>{fmt(r['br2'])}</td><td class='c'>{fmt(r['br3'])}</td>"
            "</tr>\n"
        )
    rows += (
        "<tr class='avg'><td></td><td class='name'>Comp-set average (asking)</td>"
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
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>{{TITLE}}</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:#1a1a2e; color:#e0e0e0; }

  #header { background:linear-gradient(135deg,#16213e 0%,#0f3460 100%); padding:12px 16px; display:flex; align-items:center; justify-content:space-between; gap:12px; box-shadow:0 2px 10px rgba(0,0,0,.3); z-index:1000; position:relative; }
  #header h1 { font-size:18px; font-weight:700; color:#e94560; letter-spacing:.3px; }
  #header .subtitle { font-size:11px; color:#8892b0; margin-top:2px; }
  .hbtns { display:flex; gap:8px; flex-shrink:0; }
  .hbtn { background:#e94560; border:none; color:#fff; padding:8px 14px; border-radius:20px; font-size:12px; font-weight:600; cursor:pointer; display:flex; align-items:center; gap:6px; transition:all .2s; white-space:nowrap; }
  .hbtn:hover { background:#c73650; }
  .hbtn.ghost { background:#1a1a2e; border:1px solid #34406b; color:#aeb9d6; }
  .hbtn.ghost:hover { border-color:#e94560; color:#fff; }
  .hbtn.tracking { background:#28a745; }

  #filter-bar { background:#16213e; padding:8px 12px; display:flex; gap:6px; overflow-x:auto; -webkit-overflow-scrolling:touch; scrollbar-width:none; }
  #filter-bar::-webkit-scrollbar { display:none; }
  .filter-chip { background:#1a1a2e; border:1px solid #333; color:#8892b0; padding:5px 12px; border-radius:16px; font-size:11px; font-weight:500; cursor:pointer; white-space:nowrap; transition:all .2s; flex-shrink:0; display:flex; align-items:center; gap:6px; }
  .filter-chip:hover { border-color:#e94560; color:#e94560; }
  .filter-chip.active { background:#e94560; border-color:#e94560; color:#fff; }
  .filter-chip .swatch { width:9px; height:9px; border-radius:50%; }
  .filter-chip.transit.active { background:#138a52; border-color:#138a52; }

  #map { height:calc(100vh - 110px); width:100%; }

  #stats-bar { position:absolute; bottom:20px; left:50%; transform:translateX(-50%); background:rgba(22,33,62,.95); backdrop-filter:blur(10px); padding:8px 16px; border-radius:20px; z-index:1000; font-size:12px; color:#8892b0; display:flex; gap:14px; box-shadow:0 4px 15px rgba(0,0,0,.3); white-space:nowrap; }
  #stats-bar span { color:#e94560; font-weight:700; }

  .nearest-badge { position:absolute; bottom:62px; left:50%; transform:translateX(-50%); background:rgba(233,69,96,.96); backdrop-filter:blur(10px); padding:10px 20px; border-radius:12px; z-index:1000; font-size:13px; color:#fff; box-shadow:0 4px 15px rgba(0,0,0,.3); display:none; max-width:90%; text-align:center; }
  .nearest-badge strong { display:block; font-size:14px; margin-bottom:2px; }
  .nearest-badge .dist { font-size:11px; opacity:.9; }

  .legend { background:rgba(22,33,62,.92); backdrop-filter:blur(8px); color:#cdd5e6; padding:10px 12px; border-radius:10px; box-shadow:0 2px 12px rgba(0,0,0,.4); font-size:11.5px; line-height:1.75; }
  .legend b { color:#e94560; font-size:11px; letter-spacing:.5px; text-transform:uppercase; }
  .legend .row { display:flex; align-items:center; gap:8px; }
  .legend .dot { width:13px; height:13px; border-radius:50%; flex-shrink:0; border:2px solid rgba(255,255,255,.85); }
  .legend .ln { width:20px; border-top-width:4px; border-top-style:solid; flex-shrink:0; }
  .legend .star { color:#e94560; font-size:14px; }

  .comp-marker { display:flex; align-items:center; justify-content:center; border-radius:50%; border:3px solid rgba(255,255,255,.92); box-shadow:0 2px 8px rgba(0,0,0,.5); color:#fff; font-weight:800; font-size:14px; }
  .subj-marker { width:34px; height:34px; background:#e94560; border:3px solid #fff; border-radius:50%; display:flex; align-items:center; justify-content:center; color:#fff; font-size:18px; box-shadow:0 0 0 rgba(233,69,96,.7); animation:pulse 2s infinite; }
  @keyframes pulse { 0%{box-shadow:0 0 0 0 rgba(233,69,96,.6)} 70%{box-shadow:0 0 0 18px rgba(233,69,96,0)} 100%{box-shadow:0 0 0 0 rgba(233,69,96,0)} }
  .subj-tip { background:#e94560; color:#fff; border:none; font-weight:700; font-size:11px; box-shadow:0 1px 5px rgba(0,0,0,.5); }
  .subj-tip::before { border-right-color:#e94560; }

  .leaflet-popup-content-wrapper { border-radius:12px; box-shadow:0 4px 20px rgba(0,0,0,.4); }
  .cp { font-family:inherit; max-width:280px; }
  .cp .tier { display:inline-block; font-size:9.5px; font-weight:700; text-transform:uppercase; letter-spacing:.5px; padding:2px 8px; border-radius:10px; color:#fff; margin-bottom:6px; }
  .cp h3 { font-size:15px; font-weight:800; color:#0f3460; margin-bottom:2px; }
  .cp .meta { font-size:11.5px; color:#667; margin-bottom:7px; }
  .cp .rents { font-size:12px; color:#222; line-height:1.7; }
  .cp .rents b { color:#0f3460; }
  .cp .note { font-size:11px; color:#778; margin-top:7px; line-height:1.45; }

  .sheet { background:#13182b; padding:22px 16px 50px; }
  .sheet .inner { max-width:1100px; margin:0 auto; }
  .sheet h2 { color:#e94560; font-size:15px; font-weight:800; margin-bottom:3px; }
  .sheet .sub2 { color:#8892b0; font-size:12px; margin-bottom:14px; }
  table { width:100%; border-collapse:collapse; font-size:12.5px; background:#1a1f36; border-radius:10px; overflow:hidden; box-shadow:0 2px 14px rgba(0,0,0,.3); }
  th { background:#0f3460; color:#fff; text-align:left; padding:9px 10px; font-size:11.5px; font-weight:700; }
  td { padding:7px 10px; border-bottom:1px solid #232a47; color:#cdd5e6; }
  tr:nth-child(even):not(.subject):not(.avg) td { background:#161b30; }
  td.num { text-align:center; width:34px; }
  td.name { font-weight:700; color:#fff; }
  td.c { text-align:center; white-space:nowrap; }
  td .sub { font-size:10.5px; color:#7b86a3; }
  .cdot { display:inline-flex; align-items:center; justify-content:center; width:22px; height:22px; border-radius:50%; color:#fff; font-weight:800; font-size:11.5px; }
  tr.subject td { background:#2a1430 !important; }
  tr.subject .pill { background:#e94560; color:#fff; font-size:9px; font-weight:700; padding:1px 6px; border-radius:8px; margin-left:6px; }
  tr.avg td { background:#101a30 !important; color:#fff; font-weight:700; border-top:2px solid #e94560; }
  .foot { color:#6b7596; font-size:11px; line-height:1.6; margin-top:12px; }

  @media (max-width:640px){ #header h1{font-size:15px} .hbtn{padding:7px 11px;font-size:11px} #stats-bar{font-size:11px;gap:10px} }
</style>
</head>
<body>
  <div id="header">
    <div>
      <h1>Coral Gables Class A — Rent Comps</h1>
      <div class="subtitle">{{SUBTITLE}} · as of {{ASOF}}</div>
    </div>
    <div class="hbtns">
      <button class="hbtn ghost" onclick="window.open('Coral-Gables-Comps-Map.pdf','_blank')">⤓ PDF Packet</button>
      <button class="hbtn" id="loc-btn" onclick="toggleTracking()"><span>◎</span><span id="loc-txt">Track Me</span></button>
    </div>
  </div>

  <div id="filter-bar">
    <div class="filter-chip active" data-tier="all" onclick="filterTier('all',this)">All comps</div>
    <div class="filter-chip" data-tier="premium" onclick="filterTier('premium',this)"><span class="swatch" style="background:#e94560"></span>Premium</div>
    <div class="filter-chip" data-tier="upper" onclick="filterTier('upper',this)"><span class="swatch" style="background:#ffa502"></span>Upper</div>
    <div class="filter-chip" data-tier="core" onclick="filterTier('core',this)"><span class="swatch" style="background:#2e86ff"></span>Core</div>
    <div class="filter-chip transit active" data-tier="transit" onclick="toggleTransit(this)">🚇 Transportation</div>
  </div>

  <div id="map"></div>

  <div id="stats-bar">
    Comps shown: <span id="st-count">9</span> &bull; Avg 2BR asking: <span id="st-avg">—</span> &bull; <span id="st-tier">All</span>
  </div>
  <div class="nearest-badge" id="nearest-badge">
    <strong id="near-name"></strong><span class="dist" id="near-dist"></span>
  </div>

  <div class="sheet">
    <div class="inner">
      <h2>Asking Rental Rates by Floor Plan</h2>
      <div class="sub2">Tap a marker on the map for detail · advertised rates, May–Jun 2026</div>
      <table>
        <thead><tr><th>#</th><th>Property</th><th>Address</th><th>Yr</th><th>Stories</th><th>Units</th><th>Studio</th><th>1 Bed</th><th>2 Bed</th><th>3 Bed</th></tr></thead>
        <tbody><!--ROWS--></tbody>
      </table>
      <div class="foot">Asking rents exclude concessions; several communities advertise ~1 month free, so net-effective rents run lower. “+” = quoted starting rate; “—” = plan not offered / no current price isolated. Building map pins are block-level approximations (~±150 m); street addresses are verified. Verify with leasing before underwriting.</div>
    </div>
  </div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const DATA = /*DATA*/;
const RAIL='#138a52', HWY='#f08a24', ART='#9aa3b2';

const map = L.map('map', { zoomControl:false });
L.control.zoom({ position:'topright' }).addTo(map);
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
  attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/">CARTO</a>', subdomains:'abcd', maxZoom:19
}).addTo(map);

// ── highlighted transportation overlays ──
const transit = L.layerGroup().addTo(map);
DATA.roads.forEach(r => {
  const ll = r.points.map(p => [p[0], p[1]]);
  if (r.kind === 'highway') {
    L.polyline(ll, {color:'#000', weight:8, opacity:.5}).addTo(transit);
    L.polyline(ll, {color:HWY, weight:4.5, opacity:1}).addTo(transit).bindTooltip(r.name, {sticky:true});
  } else if (r.kind === 'metrorail') {
    L.polyline(ll, {color:RAIL, weight:4, dashArray:'9 6', opacity:.95}).addTo(transit).bindTooltip(r.name, {sticky:true});
    (r.stations||[]).forEach(s => L.circleMarker([s.lat,s.lon], {radius:5, color:RAIL, weight:2, fillColor:'#fff', fillOpacity:1})
      .addTo(transit).bindTooltip(s.name+' Station', {direction:'top'}));
  } else {
    L.polyline(ll, {color:ART, weight:3, opacity:.7}).addTo(transit).bindTooltip(r.name, {sticky:true});
  }
});

// ── comp markers ──
const fmt = v => !v ? '—' : (Array.isArray(v)
  ? (v[1]==null ? '$'+v[0].toLocaleString()+'+' : (v[0]===v[1] ? '$'+v[0].toLocaleString() : '$'+v[0].toLocaleString()+'–$'+v[1].toLocaleString()))
  : '$'+v.toLocaleString());
const br2mid = c => { const v=c.rents.br2; if(!v) return null; return Array.isArray(v)?(v[1]?(v[0]+v[1])/2:v[0]):v; };

const markers = [];
DATA.comps.forEach(c => {
  const col = DATA.tiers[c.tier].color;
  const icon = L.divIcon({ className:'', iconSize:[30,30], iconAnchor:[15,15], popupAnchor:[0,-16],
    html:`<div class="comp-marker" style="width:30px;height:30px;background:${col}">${c.num}</div>` });
  const r = c.rents;
  const html = `<div class="cp">
    <span class="tier" style="background:${col}">${DATA.tiers[c.tier].label}</span>
    <h3>${c.num}. ${c.name}</h3>
    <div class="meta">${c.address} · ${c.city} ${c.zip||''}<br>${c.year||''}${c.stories?' · '+c.stories+' stories':''}${c.units?' · '+c.units+' units':''}</div>
    <div class="rents"><b>Studio</b> ${fmt(r.studio)} &nbsp;&nbsp; <b>1 BR</b> ${fmt(r.br1)}<br>
      <b>2 BR</b> ${fmt(r.br2)} &nbsp;&nbsp; <b>3 BR</b> ${fmt(r.br3)}${c.avg_psf?'<br><b>Avg</b> ~$'+c.avg_psf.toFixed(2)+'/SF':''}</div>
    ${c.note?'<div class="note">'+c.note+'</div>':''}</div>`;
  const m = L.marker([c.lat,c.lon], {icon}).bindPopup(html, {maxWidth:300});
  m.data = c; m.addTo(map); markers.push(m);
});

// ── subject site ──
const subjIcon = L.divIcon({ className:'', iconSize:[34,34], iconAnchor:[17,17], popupAnchor:[0,-18], html:'<div class="subj-marker">★</div>' });
L.marker([DATA.subject.lat, DATA.subject.lon], {icon:subjIcon, zIndexOffset:1000}).addTo(map)
  .bindPopup(`<div class="cp"><span class="tier" style="background:#e94560">Subject Site</span><h3>${DATA.subject.name}</h3><div class="note">${DATA.subject.note}</div></div>`, {maxWidth:280})
  .bindTooltip('SUBJECT · 390 Bird Rd', {permanent:true, direction:'top', className:'subj-tip', offset:[0,-14]});

const fit = markers.map(m => [m.data.lat, m.data.lon]).concat([[DATA.subject.lat, DATA.subject.lon]]);
map.fitBounds(L.latLngBounds(fit).pad(0.16));

// ── legend ──
const legend = L.control({position:'bottomright'});
legend.onAdd = () => { const d = L.DomUtil.create('div','legend'); d.innerHTML =
  `<b>Rent comps</b>
   <div class="row"><span class="star">★</span> Subject site (390 Bird Rd)</div>
   <div class="row"><span class="dot" style="background:#e94560"></span> Premium &nbsp;<span style="color:#7b86a3">2BR $5k+</span></div>
   <div class="row"><span class="dot" style="background:#ffa502"></span> Upper &nbsp;<span style="color:#7b86a3">2BR $4–5k</span></div>
   <div class="row"><span class="dot" style="background:#2e86ff"></span> Core &nbsp;<span style="color:#7b86a3">2BR &lt;$4k</span></div>
   <b style="display:block;margin-top:7px">Transit</b>
   <div class="row"><span class="ln" style="border-top-color:#f08a24"></span> Highway / expwy</div>
   <div class="row"><span class="ln" style="border-top-color:#9aa3b2"></span> Major arterial</div>
   <div class="row"><span class="ln" style="border-top-color:#138a52;border-top-style:dashed"></span> Metrorail + station</div>`;
  L.DomEvent.disableClickPropagation(d); return d; };
legend.addTo(map);

// ── filtering ──
let activeTier = 'all';
function filterTier(tier, el){
  activeTier = tier;
  document.querySelectorAll('.filter-chip[data-tier]').forEach(c => { if(c.dataset.tier!=='transit') c.classList.remove('active'); });
  el.classList.add('active');
  markers.forEach(m => (tier==='all'||m.data.tier===tier) ? m.addTo(map) : map.removeLayer(m));
  updateStats();
}
function toggleTransit(el){ el.classList.toggle('active'); el.classList.contains('active') ? transit.addTo(map) : map.removeLayer(transit); }
function updateStats(){
  const vis = markers.filter(m => map.hasLayer(m));
  document.getElementById('st-count').textContent = vis.length;
  const mids = vis.map(m => br2mid(m.data)).filter(x => x);
  document.getElementById('st-avg').textContent = mids.length ? '$'+Math.round(mids.reduce((a,b)=>a+b,0)/mids.length).toLocaleString() : '—';
  document.getElementById('st-tier').textContent = activeTier==='all' ? 'All tiers' : (DATA.tiers[activeTier]?DATA.tiers[activeTier].label:activeTier);
}
updateStats();

// ── geolocation: nearest comp (handy when driving the site) ──
let tracking=false, watchId=null, uMarker=null, uCircle=null;
function toggleTracking(){ tracking ? stopTracking() : startTracking(); }
function startTracking(){
  if(!navigator.geolocation){ alert('Geolocation is not supported by your browser.'); return; }
  const b=document.getElementById('loc-btn'); b.classList.add('tracking'); document.getElementById('loc-txt').textContent='Tracking…'; tracking=true;
  watchId=navigator.geolocation.watchPosition(onLoc, onLocErr, {enableHighAccuracy:true, maximumAge:5000, timeout:15000});
}
function stopTracking(){
  if(watchId!==null){ navigator.geolocation.clearWatch(watchId); watchId=null; }
  if(uMarker){ map.removeLayer(uMarker); uMarker=null; } if(uCircle){ map.removeLayer(uCircle); uCircle=null; }
  const b=document.getElementById('loc-btn'); b.classList.remove('tracking'); document.getElementById('loc-txt').textContent='Track Me'; tracking=false;
  document.getElementById('nearest-badge').style.display='none';
}
function onLoc(p){
  const {latitude:la, longitude:lo, accuracy:ac} = p.coords;
  if(!uMarker){
    uMarker = L.marker([la,lo], {icon:L.divIcon({className:'', iconSize:[18,18], iconAnchor:[9,9], html:'<div style="width:18px;height:18px;background:#fff;border:3px solid #e94560;border-radius:50%;box-shadow:0 0 12px rgba(233,69,96,.8)"></div>'}), zIndexOffset:2000}).addTo(map);
    uCircle = L.circle([la,lo], {radius:ac, color:'#e94560', fillColor:'#e94560', fillOpacity:.08, weight:1, opacity:.35}).addTo(map);
    map.setView([la,lo], 14);
  } else { uMarker.setLatLng([la,lo]); uCircle.setLatLng([la,lo]).setRadius(ac); }
  nearestComp(la,lo);
}
function onLocErr(e){ alert('Location error: '+e.message); stopTracking(); }
function haversineMi(a,b,c,d){ const R=3958.8, t=x=>x*Math.PI/180, dLa=t(c-a), dLo=t(d-b);
  const h=Math.sin(dLa/2)**2 + Math.cos(t(a))*Math.cos(t(c))*Math.sin(dLo/2)**2; return R*2*Math.atan2(Math.sqrt(h), Math.sqrt(1-h)); }
function nearestComp(la,lo){
  let best=null, min=Infinity;
  markers.filter(m=>map.hasLayer(m)).forEach(m=>{ const d=haversineMi(la,lo,m.data.lat,m.data.lon); if(d<min){min=d; best=m.data;} });
  const badge=document.getElementById('nearest-badge');
  if(best){ document.getElementById('near-name').textContent=best.num+'. '+best.name;
    document.getElementById('near-dist').textContent='Nearest comp · '+(min<0.19?Math.round(min*5280)+' ft':min.toFixed(1)+' mi')+' away';
    badge.style.display='block'; } else badge.style.display='none';
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
