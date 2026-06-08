# -*- coding: utf-8 -*-
"""
Coral Gables apartment comps — single source of truth for the PDF
(build_pdf.py) and the interactive HTML map (build_html.py).

Coordinates are decimal degrees (WGS84). Live geocoders were unreachable
during research, so building coordinates are block-level approximations
anchored to verified street addresses / Metrorail stations and are good for
a locator map (not survey-grade). Street ADDRESSES are verified and are the
authoritative field for driving to each site.

Asking rents are advertised monthly $/unit figures pulled from listing
aggregators and property sites in May–June 2026; single values mean
"starting at." Rents exclude concessions (several properties advertise ~1
month free) and should be re-verified with leasing before underwriting.
"""

REPORT_TITLE = "Coral Gables Class A Multifamily — Rent Comparables"
SUBTITLE = "Prepared for site evaluation: 390 Bird Road, Coral Gables, FL"
AS_OF = "June 2026"

# Subject development site. Verified: 390 Bird Rd = Bird Rd (SW 40 St) x Le Jeune
# Rd (SW 42 Av), ZIP 33146, Miami-Dade parcel 03-4120-017-0010 (~21,670 sf),
# adjacent to The Shops at Merrick Park; approved 10-story mixed-use ("Gables
# Living"). Corroborated by 6+ sources (LoopNet, Berkadia, Mattoni, FDOT, etc.).
SUBJECT = {
    "name": "390 Bird Road (Subject Site)",
    "short": "SUBJECT SITE",
    "address": "390 Bird Rd @ Le Jeune Rd",
    "lat": 25.7340,
    "lon": -80.2625,
    "note": "Proposed 10-story Class A apartments. Bird Rd x Le Jeune Rd, next to Shops at Merrick Park.",
}

# rents: [low, high] monthly $; a single effective value uses [v, v] or [v, None]
# ("starting at"); None means not offered / not isolated.
COMPS = [
    {
        "num": 1, "name": "Cascade at Link", "city": "Miami, FL",
        "address": "3050 SW 37th Ave (Douglas Rd)", "zip": "33133",
        "lat": 25.7332, "lon": -80.2545,
        "year": 2023, "stories": 37, "units": 421,
        "rents": {"studio": [2461, 2820], "br1": [2690, 3500], "br2": [3260, 4000], "br3": [8197, 8337]},
        "avg_psf": 4.3,
        "note": "37-story Metrorail-adjacent tower at Link at Douglas; pool, outdoor cinema, Milam's Market retail. ~1 mo. free on select units.",
    },
    {
        "num": 2, "name": "Core at Link", "city": "Miami, FL",
        "address": "3060 SW 37th Ave (Douglas Rd)", "zip": "33133",
        "lat": 25.7316, "lon": -80.2558,
        "year": 2021, "stories": 22, "units": 312,
        "rents": {"studio": [1893, 3054], "br1": [2443, 3200], "br2": [3333, 3807], "br3": None},
        "avg_psf": 3.7,
        "note": "First Link at Douglas tower; rooftop pool, gym, yoga; Metrorail-adjacent. ~1 mo. free on studios/1BR. No 3BR plan.",
    },
    {
        "num": 3, "name": "The Reserve at the Plaza", "city": "Coral Gables, FL",
        "address": "122 Sevilla Ave (at Ponce de Leon)", "zip": "33134",
        "lat": 25.7500, "lon": -80.2582,
        "year": 2022, "stories": 18, "units": 174,
        "rents": {"studio": [3199, None], "br1": [3099, None], "br2": [5499, None], "br3": [7899, 9999]},
        "avg_psf": 4.85,
        "note": "In the Plaza Coral Gables mixed-use (Loews hotel + Class A office); JLL-managed; highest rents in the set. Walk to Miracle Mile.",
    },
    {
        "num": 4, "name": "Avalon Merrick Park", "city": "Miami, FL",
        "address": "3811 Shipping Ave (at Merrick Park)", "zip": "33146",
        "lat": 25.7342, "lon": -80.2572,
        "year": 2024, "stories": 20, "units": 254,
        "rents": {"studio": [2320, 2345], "br1": [2690, None], "br2": [4125, None], "br3": None},
        "avg_psf": 4.6,
        "note": "AvalonBay / Mast Capital; adjacent to Shops at Merrick Park; infinity pool, coworking, pet spa. Lowest 1BR entry in the set.",
    },
    {
        "num": 5, "name": "Grove Central Residences", "city": "Miami, FL",
        "address": "2800 SW 27th Terrace (Coconut Grove Stn)", "zip": "33133",
        "lat": 25.7385, "lon": -80.2405,   # atop Coconut Grove Metrorail on US-1
        "year": 2024, "stories": 23, "units": 402,
        "rents": {"studio": [2150, 3065], "br1": [3290, 3820], "br2": [4210, 4230], "br3": None},
        "avg_psf": None,
        "note": "Terra / Greystar; built atop Coconut Grove Metrorail + The Underline; Target/Sprouts retail. ~1 mo. free.",
    },
    {
        "num": 6, "name": "Gables Columbus Center", "city": "Coral Gables, FL",
        "address": "60 Minorca Ave (off Miracle Mile)", "zip": "33134",
        "lat": 25.7476, "lon": -80.2593,
        "year": 2018, "stories": 18, "units": 200,
        "rents": {"studio": [3051, None], "br1": [3576, None], "br2": [4313, None], "br3": [7095, None]},
        "avg_psf": 4.3,
        "note": "Gables Residential; downtown Coral Gables off Miracle Mile; rooftop Sky Lounge, elevated pool; Walk Score 98.",
    },
    {
        "num": 7, "name": "Blume Coral Gables", "city": "Miami, FL",
        "address": "1501 SW 37th Ave (Douglas Rd)", "zip": "33145",
        "lat": 25.7585, "lon": -80.2549,
        "year": 2019, "stories": 14, "units": 100,
        "rents": {"studio": [2800, None], "br1": [2550, 2800], "br2": [3165, 3800], "br3": None},
        "avg_psf": 3.6,
        "note": "Boutique luxury high-rise; 6th-floor resort pool/sundeck; near Miracle Mile & Calle Ocho. Studio figure is soft (limited availability).",
    },
    {
        "num": 8, "name": "The Residences at Thesis", "city": "Coral Gables, FL",
        "address": "1340 S Dixie Hwy (US-1, opp. UM)", "zip": "33146",
        "lat": 25.7172, "lon": -80.2772,
        "year": 2020, "stories": 6, "units": 204,
        "rents": {"studio": [3252, 3536], "br1": [4472, 4582], "br2": [6389, None], "br3": [6908, None]},
        "avg_psf": None,
        "note": "Paseo de la Riviera; on US-1 across from the University of Miami; hotel-integrated, UM shuttle. Premium UM-adjacent pricing.",
    },
    {
        "num": 9, "name": "MB Station", "city": "Miami, FL",
        "address": "3170 Coral Way (SW 22nd St)", "zip": "33145",
        "lat": 25.7502, "lon": -80.2438,
        "year": 2020, "stories": 17, "units": 190,
        "rents": {"studio": [2189, 2372], "br1": [2679, 2931], "br2": [3531, 3727], "br3": None},
        "avg_psf": 3.8,
        "note": "CADE Capital; rooftop pool with 360° views; Coral Way transit-oriented, near Douglas Rd Metrorail. No 3BR plan.",
    },
]

# Transportation corridors (waypoints verified/derived from Metrorail station
# coords + Miami grid section lines; good for polylines, ~+/-150 m).
# kind: highway | arterial | metrorail
ROADS = [
    {"name": "US-1 / South Dixie Hwy", "kind": "highway",
     "points": [[25.7588, -80.1937], [25.7497, -80.2118], [25.7385, -80.2405],
                [25.7325, -80.2550], [25.7147, -80.2767], [25.7019, -80.2915], [25.6850, -80.3137]]},
    {"name": "SR-826 Palmetto Expwy", "kind": "highway",
     "points": [[25.7620, -80.3370], [25.7340, -80.3372], [25.7030, -80.3380], [25.6880, -80.3370]]},
    {"name": "SR-874 Don Shula Expwy", "kind": "highway",
     "points": [[25.6880, -80.3370], [25.6770, -80.3470], [25.6680, -80.3560]]},
    {"name": "Bird Rd (SW 40 St)", "kind": "arterial",
     "points": [[25.7341, -80.2250], [25.7340, -80.2625], [25.7338, -80.3000], [25.7336, -80.3372]]},
    {"name": "Le Jeune Rd (SW 42 Av)", "kind": "arterial",
     "points": [[25.7600, -80.2627], [25.7340, -80.2627], [25.7150, -80.2627]]},
    {"name": "Ponce de Leon Blvd", "kind": "arterial",
     "points": [[25.7588, -80.2575], [25.7430, -80.2640], [25.7147, -80.2767]]},
    {"name": "Coral Way (SW 22 St)", "kind": "arterial",
     "points": [[25.7607, -80.1930], [25.7560, -80.2480], [25.7550, -80.2780]]},
    {"name": "Metrorail (US-1 line)", "kind": "metrorail",
     "points": [[25.7588, -80.1937], [25.7497, -80.2118], [25.7385, -80.2405],
                [25.7325, -80.2550], [25.7147, -80.2767], [25.7019, -80.2915], [25.6850, -80.3137]],
     "stations": [
         {"name": "Vizcaya", "lat": 25.7497, "lon": -80.2118},
         {"name": "Coconut Grove", "lat": 25.7385, "lon": -80.2405},
         {"name": "Douglas Road", "lat": 25.7325, "lon": -80.2550},
         {"name": "University", "lat": 25.7147, "lon": -80.2767},
         {"name": "South Miami", "lat": 25.7019, "lon": -80.2915},
     ]},
]
