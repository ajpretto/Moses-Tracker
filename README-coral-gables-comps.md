# Coral Gables Class A Multifamily — Rent Comparables

Comp package for the **390 Bird Road, Coral Gables, FL** site evaluation
(proposed 10-story Class A apartments). Built as a standalone deliverable,
separate from the repo's existing Robert Moses landmarks map.

## Deliverables

| File | What it is |
|------|------------|
| **`Coral-Gables-Comps-Map.pdf`** | Ready-to-send 3-page PDF: (1) locator map with the subject site, 9 comps and highlighted transportation; (2) asking-rent table by floor plan; (3) notes, methodology & sources. **This is the downloadable map for the boss.** |
| **`coral-gables-comps.html`** | Interactive map styled like the repo's Robert Moses landmarks map: **dark full-screen Leaflet map** over a real CARTO street basemap, **numbered comp pins colored by rent tier**, scrollable **filter chips** (All / Premium / Upper / Core / Transportation), rich popups, a **stats bar**, a legend, and a **"Track Me"** geolocator that surfaces the **nearest comp** (handy when driving the site). The header **PDF Packet** button opens the PDF above. |
| `comps_data.py` | Single source of truth (addresses, coordinates, rents, road geometry). Edit here and regenerate. |
| `build_pdf.py` / `build_html.py` | Generators that read `comps_data.py`. |
| `preview_dark.py` | Renders a static PNG preview of the dark map's styling (for review without a browser). |

## Regenerate

```bash
pip install reportlab          # one-time
python3 build_pdf.py           # -> Coral-Gables-Comps-Map.pdf
python3 build_html.py          # -> coral-gables-comps.html
```

## The comps (asking rents, May–Jun 2026)

Nine Class A communities (delivered ~2018–2024) along the US-1 / Metrorail
corridor and downtown Coral Gables:

1. Cascade at Link · 2. Core at Link · 3. The Reserve at the Plaza ·
4. Avalon Merrick Park · 5. Grove Central Residences · 6. Gables Columbus
Center · 7. Blume Coral Gables · 8. The Residences at Thesis · 9. MB Station

## Data notes

- **Street addresses are verified** and are the authoritative field for
  visiting each site. Map marker **coordinates are block-level
  approximations (~±150 m)** anchored to verified addresses and Metrorail
  station locations — fine for a locator map, not survey-grade.
- **Asking rents** are advertised rates gathered from property websites and
  listing aggregators (Apartments.com, Zillow, Rent.com, RentCafe). They
  exclude concessions; several communities advertise ~1 month free, so
  net-effective rents run lower. `+` = quoted starting rate. Re-verify with
  leasing before underwriting.
- The Palmetto (SR-826) and Don Shula (SR-874) expressways sit 2–3 mi
  west/southwest of the cluster and are shown as directional pointers so the
  comparables stay legible.
