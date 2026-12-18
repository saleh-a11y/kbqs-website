#!/usr/bin/env python3
"""Builds the kbqs.co.za website: every page shares one header, footer, stylesheet and project list.

Edit the content here, then run:  python3 build.py
"""
import json, html, os, urllib.parse, hashlib

SITE = "https://www.kbqs.co.za"
PHONE, PHONE_INTL = "082 321 3329", "+27823213329"
EMAIL = "info@kbqs.co.za"
PLANS_EMAIL = os.environ.get("PLANS_EMAIL", "")  # where uploaded plans are emailed; set as an environment variable, never hard-coded here
ADDRESS = "14 Manie Maritz Street, Beyers Park, Boksburg"
WA = "https://wa.me/27823213329"
ROOT = os.path.dirname(os.path.abspath(__file__))


def img(photo, w=2000):
    """Free-licence Unsplash photo (Unsplash License)."""
    return f"https://images.unsplash.com/{photo}?fm=jpg&q=65&w={w}&auto=format&fit=crop"


def wa(text=""):
    return WA + ("?text=" + urllib.parse.quote(text, safe="") if text else "")


def e(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- project data (one list, used everywhere)
TOWNS = {
    "joburg": ["Johannesburg", -26.204, 28.047], "pretoria": ["Pretoria", -25.735, 28.19], "midrand": ["Midrand", -26.0, 28.11],
    "olifants": ["Olifantsfontein", -25.96, 28.235], "germiston": ["Germiston", -26.218, 28.168], "wadeville": ["Wadeville", -26.27, 28.18],
    "boksburg": ["Boksburg", -26.212, 28.259], "benoni": ["Benoni", -26.188, 28.32], "brakpan": ["Brakpan", -26.237, 28.37],
    "springs": ["Springs", -26.254, 28.44], "nigel": ["Nigel", -26.43, 28.475], "dunnottar": ["Dunnottar", -26.342, 28.43],
    "duduza": ["Duduza", -26.372, 28.405], "tsakane": ["Tsakane", -26.352, 28.37], "daveyton": ["Daveyton and Etwatwa", -26.13, 28.43],
    "tokoza": ["Tokoza", -26.355, 28.135], "katlehong": ["Katlehong and Zonkizizwe", -26.345, 28.168], "vosloorus": ["Vosloorus", -26.35, 28.205],
    "leslie": ["Leslie, Mpumalanga", -26.38, 28.93], "rustenburg": ["Rustenburg", -25.667, 27.242],
    "tubatse": ["Burgersfort, Limpopo", -24.6604, 30.3116],
    "thohoyandou": ["Thohoyandou, Limpopo", -22.9461, 30.4796],
}
CATS = [
    ["all", "All projects"], ["tk", "Turnkey"], ["pm", "Project management"], ["shop", "Shopfitting"], ["fire", "Fire stations and transport"], ["police", "Police stations"],
    ["health", "Clinics and hospitals"], ["edu", "Schools and colleges"], ["lib", "Libraries"], ["house", "Social housing"],
    ["ind", "Industrial and commercial"], ["rel", "Religious and residential"], ["maint", "Maintenance contracts"],
]
P = [
    {"n": "Levisons turnkey shop fit-out, Tubatse Crossing Mall", "c": "shop", "y": "2026", "t": "tubatse", "tk": 1},
    {"n": "Levisons turnkey shop fit-out, Thavhani Mall", "c": "shop", "y": "2026", "t": "thohoyandou", "tk": 1},
    {"n": "Office kitchen refit (client name withheld)", "c": "ind", "y": "2026", "t": None, "tk": 1},
    {"n": "Plastic Plant Extension (client name withheld)", "c": "ind", "y": "2026", "t": None},
    {"n": "Canopy Extension (client name withheld)", "c": "ind", "y": "2026", "t": None},
    {"n": "Vosloorus Bus Depot", "c": "fire", "y": "2021", "t": "vosloorus"},
    {"n": "New Olifantsfontein Fire Station", "c": "fire", "y": "2020", "t": "olifants"},
    {"n": "Restoration of the old Germiston Fire Station", "c": "fire", "y": "2019", "t": "germiston"},
    {"n": "Zonkizizwe Fire Station", "c": "fire", "y": "2014", "t": "katlehong"},
    {"n": "Tsakane Fire Station", "c": "fire", "y": "2011", "t": "tsakane"},
    {"n": "Etwatwa Fire Station", "c": "fire", "y": "2009", "t": "daveyton"},
    {"n": "Leslie Police Station", "c": "police", "y": "2016", "t": "leslie"},
    {"n": "Actonville Police Station", "c": "police", "y": "2013", "t": "benoni"},
    {"n": "Duduza Police Station", "c": "police", "y": "2010", "t": "duduza"},
    {"n": "Dunnottar Police Station", "c": "police", "y": "2009", "t": "dunnottar"},
    {"n": "Tokoza Police Station", "c": "police", "y": "2006", "t": "tokoza"},
    {"n": "Crownmed Day Hospital: Radiology", "c": "health", "y": "In progress", "t": None, "tk": 1},
    {"n": "Crownmed Day Hospital: Optometry", "c": "health", "y": "In progress", "t": None, "tk": 1},
    {"n": "Crownmed Day Hospital: Pharmacy", "c": "health", "y": "In progress", "t": None, "tk": 1},
    {"n": "Khumalo Clinic", "c": "health", "y": "2016", "t": None},
    {"n": "Villa Lisa Clinic", "c": "health", "y": "2015", "t": "boksburg"},
    {"n": "Springs Clinic", "c": "health", "y": "2013", "t": "springs"},
    {"n": "Joy Clinic", "c": "health", "y": "2013", "t": None},
    {"n": "Summerfield Primary School", "c": "edu", "y": "2022", "t": "boksburg"},
    {"n": "Benoni Primary School: new school block", "c": "edu", "y": "2021", "t": "benoni", "tk": 1},
    {"n": "Katlehong Stadium", "c": "edu", "y": "2020", "t": "katlehong"},
    {"n": "Willowmoore Secondary School: new school block", "c": "edu", "y": "2020", "t": "benoni", "tk": 1},
    {"n": "Daspoort School", "c": "edu", "y": "2016", "t": "pretoria"},
    {"n": "Botse Botse School", "c": "edu", "y": "2015", "t": None},
    {"n": "Ekurhuleni West College (various)", "c": "edu", "y": "2015", "t": "germiston"},
    {"n": "Amogalang School", "c": "edu", "y": "2014", "t": None},
    {"n": "Tshegofatsong School", "c": "edu", "y": "2014", "t": None},
    {"n": "HP Mokoka Library", "c": "lib", "y": "2025", "t": None},
    {"n": "Isaac Mokoena Library", "c": "lib", "y": "2025", "t": None},
    {"n": "Springs Public Library", "c": "lib", "y": "2020", "t": "springs"},
    {"n": "Brakpan Library", "c": "lib", "y": "2013", "t": "brakpan"},
    {"n": "City Deep Estate: 300+ social housing units", "c": "house", "y": "2015", "t": "joburg"},
    {"n": "City Deep Estate: infrastructure", "c": "house", "y": "2012", "t": "joburg"},
    {"n": "Balavista housing", "c": "house", "y": "2012", "t": "joburg"},
    {"n": "Rosabel Flats", "c": "house", "y": "2011", "t": "joburg"},
    {"n": "Citrine Court: 79 social housing units", "c": "house", "y": "2010", "t": "joburg"},
    {"n": "Industrial Warehouse Development (client name withheld): portal frame steel structure, power-floated floor and paving", "c": "ind", "y": "In progress", "t": None, "tk": 1},
    {"n": "Bliss Brands: Tank farm", "c": "ind", "y": "2024", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: Road construction", "c": "ind", "y": "2024", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: Generator plinth", "c": "ind", "y": "2024", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: Masjid", "c": "ind", "y": "2022", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: Truck port", "c": "ind", "y": "2022", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: Guardhouse", "c": "ind", "y": "2022", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: Springbok office upgrade", "c": "ind", "y": "2021", "t": None, "tk": 1},
    {"n": "Bliss Brands: Bulk earthworks and boundary wall", "c": "ind", "y": "2021", "t": "wadeville", "tk": 1},
    {"n": "Bliss Brands: New warehouse", "c": "ind", "y": "2020", "t": "wadeville", "tk": 1},
    {"n": "M5 Auto showroom slab", "c": "ind", "y": "2023", "t": None, "tk": 1},
    {"n": "Driehoek offices, City of Ekurhuleni", "c": "ind", "y": "2014", "t": "germiston"},
    {"n": "Driehoek warehouse, City of Ekurhuleni", "c": "ind", "y": "2013", "t": "germiston"},
    {"n": "Bliss Chemicals industrial plant", "c": "ind", "y": "2013", "t": None},
    {"n": "Nigel Shopping Centre", "c": "ind", "y": "2010", "t": "nigel"},
    {"n": "New masjid, Rustenburg", "c": "rel", "y": "2025", "t": "rustenburg", "pm": 1},
    {"n": "Prayer room, Crownmed Day Hospital, Fordsburg", "c": "rel", "y": "2025", "t": "joburg", "tk": 1},
    {"n": "Masjidul Muslimeen, Mackenzie Park (client: Mifta ul Khair)", "c": "rel", "y": "2024", "t": "benoni", "tk": 1},
    {"n": "Saxonwold apartments", "c": "rel", "y": "2016", "t": "joburg"},
    {"n": "Boksburg housing", "c": "rel", "y": "2014", "t": "boksburg"},
    {"n": "New private houses", "c": "rel", "y": "2018 and 2019", "t": None, "tk": 1},
    {"n": "Waterfall Estate", "c": "rel", "y": "", "t": "midrand"},
    {"n": "John Barrable Hall", "c": "maint", "y": "2016", "t": "benoni"},
    {"n": "Brakpan civic centre waterproofing", "c": "maint", "y": "2016", "t": "brakpan"},
    {"n": "Brakpan mechanical school", "c": "maint", "y": "2016", "t": "brakpan"},
    {"n": "Scribante flats", "c": "maint", "y": "2016", "t": None},
    {"n": "Roof upgrade, Daveyton", "c": "maint", "y": "2016", "t": "daveyton"},
]


def _rec_key(p):  # newest first: in progress on top, then latest year, no year last
    if p["y"] == "In progress":
        return 9999
    ys = [int(x) for x in __import__("re").findall(r"\d{4}", p["y"] or "")]
    return max(ys) if ys else 0


P.sort(key=_rec_key, reverse=True)  # stable: same year keeps the order above

# Areas, nearest first (from the marketing plan)
AREAS = [("Boksburg", "boksburg"), ("Benoni", "benoni"), ("Germiston", "germiston"), ("Kempton Park", None), ("Brakpan", "brakpan"),
         ("Springs", "springs"), ("Alberton", None), ("Edenvale", None), ("Bedfordview", None), ("Johannesburg", "joburg"),
         ("Midrand", "midrand"), ("Centurion", None), ("Pretoria", "pretoria")]
AREA_NAMES = [a for a, _ in AREAS]

GALLERY = [  # own project photos, used only in project sections
    ("crownmed-jamaat-khana.jpg", 485, 364, "New prayer room with ablution area", "Prayer room and ablution area", "Client: Crownmed Day Hospital. Fordsburg", "2025"),
    ("benoni-primary.jpg", 346, 462, "New face-brick school block", "New school block", "Client: Benoni Primary School. Benoni", "2021"),
    ("willowmoore-secondary.jpg", 634, 308, "New school block with a red roof", "New school block", "Client: Willowmoore Secondary School. Benoni", "2020"),
    ("new-house.jpg", 346, 462, "Modern double-storey house", "New houses", "Client: private clients", "2018 and 2019"),
    ("masjidul-muslimeen-3.png", 515, 388, "Masjidul Muslimeen, Mackenzie Park: front view with minarets", "Masjidul Muslimeen", "Client: Mifta ul Khair. Mackenzie Park, Benoni", "2024"),
]
GALLERY.sort(key=lambda g: int(g[6][-4:]), reverse=True)  # newest first

CERTS = [  # Nawaaz Bismilla's qualifications (cleaned-up photos of the framed originals)
    dict(f="cert-sacqsp-professional-qs", w=1500, h=962, sw=760, sh=487, title="Registered Quantity Surveyor",
         org="South African Council for the Quantity Surveying Profession (SACQSP)", meta="Registration no. 2827, 12 November 1998",
         alt="SACQSP certificate registering Nawaaz Ahmed Bismilla as a quantity surveyor, number 2827, dated 12 November 1998"),
    dict(f="cert-wits-bsc-qs", w=1000, h=1385, sw=520, sh=720, title="BSc Quantity Surveying",
         org="University of the Witwatersrand, Johannesburg", meta="Degree conferred 23 May 1995",
         alt="Wits University degree certificate: Nawaaz Ahmed Bismilla, Bachelor of Science in Quantity Surveying, 23 May 1995"),
    dict(f="cert-asaqs-member", w=1450, h=998, sw=760, sh=523, title="Member of the ASAQS",
         org="Association of South African Quantity Surveyors", meta="Member no. 3406, since 1 December 1994",
         alt="ASAQS certificate: Nawaaz Ahmed Bismilla enrolled as an ordinary member, number 3406, 1 December 1994"),
    dict(f="cert-sacqsp-qs-in-training", w=1360, h=930, sw=760, sh=519, title="Quantity Surveyor in Training",
         org="South African Council for the Quantity Surveying Profession (SACQSP)", meta="Registration no. 1551, 1 December 1994",
         alt="SACQSP certificate registering Nawaaz Ahmed Bismilla as a quantity surveyor in training, number 1551, 1 December 1994"),
]
CERT = {c["f"]: c for c in CERTS}


def cert_caption(c):
    return f'{c["title"]}, {c["org"]}. {c["meta"]}.'


def cert_grid():
    cards = "".join(f'''<figure class="cert"><a href="img/{c["f"]}.jpg" data-lightbox data-caption="{e(cert_caption(c))}"><img src="img/{c["f"]}-sm.jpg" alt="{e(c["alt"])}" width="{c["sw"]}" height="{c["sh"]}" loading="lazy"></a><figcaption><b>{e(c["title"])}</b><span>{e(c["org"])}</span><span>{e(c["meta"])}</span></figcaption></figure>''' for c in CERTS)
    return f'<div class="certs">{cards}</div>'


LEVISONS = [  # own photos: Levisons, Tubatse Crossing Mall (November 2026)
    ("levisons-storefront", 820, 615, "Levisons shopfront with illuminated signage and display windows"),
    ("levisons-interior", 820, 615, "Store interior with ring pendant lights and illuminated display walls"),
    ("levisons-shop-floor", 820, 615, "Shop floor with display tables and wall bays"),
    ("levisons-cash-desk", 615, 820, "Display plinths and the curved cash desk"),
    ("levisons-window", 615, 820, "Window display with mannequins and a lightbox"),
    ("levisons-shoe-wall", 820, 615, "Illuminated shoe display wall"),
    ("levisons-suit-bay", 820, 615, "Suit display bay with shelf and hanging rail"),
    ("levisons-display-table", 820, 615, "Steel and glass display table"),
    ("levisons-display-bay", 820, 615, "Wall display bay with LED edge lighting"),
]
LEVISONS_TH = [  # own photos: Levisons, Thavhani Mall, Thohoyandou (completed 4 December 2026)
    ("levisons-thavhani-01", 820, 615, "Store interior with ring pendant lights, display walls and a curved cash desk"),
    ("levisons-thavhani-02", 820, 615, "Suits, shirts and shoes on a lit display wall"),
    ("levisons-thavhani-03", 820, 615, "Suit bay with jackets on a rail and shoes on a display plinth"),
    ("levisons-thavhani-04", 615, 820, "Illuminated shelves of folded knitwear and polo shirts"),
    ("levisons-thavhani-05", 820, 615, "Glass-top display table with printed T-shirts"),
    ("levisons-thavhani-06", 615, 820, "Handbags on white shelves beside the glass shopfront"),
    ("levisons-thavhani-07", 820, 615, "Illuminated sneaker wall"),
    ("levisons-thavhani-08", 820, 615, "Sneaker walls and lounge chairs"),
    ("levisons-thavhani-09", 820, 615, "Polo shirts on a wall rail and a display table of folded shirts"),
    ("levisons-thavhani-10", 615, 820, "Levisons shopfront with illuminated sign and glass entrance doors"),
]
THAVHANI_WHERE = "Levisons, Thavhani Mall, Thohoyandou: turnkey shop fit-out, December 2026"
WH_DONE = [  # own photos: the completed warehouse, December 2026 (people and phone watermark removed); first = cover
    ("warehouse-done-front", 820, 379, "The completed warehouse: green cladding, face-brick plinth, entrance opening and new paving"),
    ("warehouse-done-side", 820, 379, "The finished warehouse from the corner: curved eaves, translucent light sheets and face-brick plinth"),
    ("warehouse-done-long", 820, 379, "The full length of the completed warehouse along the embankment"),
    ("warehouse-done-entrance", 820, 379, "Front of the finished warehouse with ventilation louvres either side of the entrance"),
    ("warehouse-done-paving", 820, 379, "New interlocking paving in the yard, with the palisade fence"),
    ("warehouse-done-corner", 640, 1386, "Corner of the finished warehouse with the face-brick plinth and louvres"),
    ("warehouse-done-walkway", 640, 1386, "Paved walkway between the warehouse and the boundary fence"),
    ("warehouse-done-floodlights", 640, 1386, "Floodlights fixed to the corner of the completed warehouse"),
    ("warehouse-done-inside-1", 820, 379, "Inside the finished warehouse: steel portal frames, high-bay lights and natural light through the wall sheets"),
    ("warehouse-done-inside-2", 820, 379, "The full length of the warehouse interior with the power-floated floor"),
    ("warehouse-done-inside-3", 820, 379, "Interior looking towards the entrance, with louvres on the end wall"),
    ("warehouse-done-inside-4", 820, 379, "Interior view of the end wall and entrance"),
    ("warehouse-done-inside-5", 640, 1386, "Looking along the warehouse to the open entrance"),
    ("warehouse-done-inside-6", 640, 1386, "High-bay lights hung from the steel roof structure"),
    ("warehouse-done-inside-7", 640, 1386, "Steel frames and translucent light sheets along the side wall"),
]
WAREHOUSE = [  # own photos: new warehouse, in progress since November 2026 (stills from site videos, upscaled)
    ("warehouse-shutter-front", 820, 615, "The new warehouse entrance with the roller shutter door fitted and the green cladding complete"),
    ("warehouse-floodlights", 640, 853, "Floodlights installed on the corner of the new warehouse, with the green cladding and brick plinth complete"),
    ("warehouse-interior", 640, 853, "Inside the new warehouse: steel portal frames, lined roof, high-bay lights and the power-floated floor"),
    ("warehouse-roof-ridge", 640, 853, "Green roof sheeting with the ridge capping fixed along the top of the new warehouse"),
    ("warehouse-side-wall", 640, 853, "Side of the new warehouse: face-brick plinth, green side cladding, translucent light sheets and electrical conduit"),
    ("warehouse-sheeting-2", 640, 853, "Progress: roof sheeting started over the portal frames, with high-bay lights already hung"),
    ("warehouse-sheeting-1", 640, 853, "Progress: roof sheeting and side cladding going up"),
    ("warehouse-sheeting-3", 640, 427, "Progress: green cladding on the gate end beside the new boundary wall"),
    ("warehouse-roller-shutter", 640, 853, "Roller shutter door with a pedestrian access door, installed in the new warehouse"),
    ("warehouse-progress-3", 640, 853, "Progress: green sheeting on the end wall, paving in front"),
    ("warehouse-progress-1", 820, 461, "Progress: steel portal frames erected on the slab"),
    ("warehouse-progress-2", 640, 1138, "Progress: close-up of the steel frame"),
    ("warehouse-power-floating-dusk", 640, 1138, "Power floating the warehouse floor at dusk"),
    ("warehouse-power-float", 640, 1138, "Power floating machines on the new floor slab"),
    ("warehouse-slab-floating", 640, 1138, "Floor slab being finished with power floats"),
    ("warehouse-finished-slab", 640, 1138, "The finished power-floated warehouse floor"),
    ("warehouse-slab-complete-1", 820, 615, "The completed floor slab and brick boundary wall beside the palisade fence, before the steel went up"),
    ("warehouse-slab-complete-2", 820, 615, "Brick boundary wall along the palisade fence at the finished slab stage"),
    ("warehouse-slab-complete-3", 820, 615, "The completed slab and boundary wall at the back of the site"),
    ("warehouse-slab-complete-4", 820, 615, "The completed warehouse slab with the boundary wall on three sides"),
    ("warehouse-plastic", 820, 379, "Plastic laid under the floor slab"),
    ("warehouse-foundation-pour", 640, 1138, "Concrete truck pouring the foundations"),
    ("warehouse-boundary-wall", 640, 1138, "New boundary wall along the palisade fence"),
    ("warehouse-laying-paving", 640, 1138, "Laying interlocking paving outside the warehouse"),
    ("warehouse-paving", 640, 1138, "Paving outside the warehouse"),
]
WH_CARD = ("warehouse-power-floating-dusk-sm.jpg", 640, 1138, "Power floating the new warehouse floor at dusk", "Industrial Warehouse Development, turnkey", "Client name withheld. Steel structure, power-floated floor, paving and electrical", "In progress")
WH_WHERE = "Industrial Warehouse Development, November to December 2026"


KITCHEN = [  # own photos: office kitchen refit (2026), completed in one week; client name withheld
    ("office-kitchen-after-2", 820, 615, "After: the refitted office kitchen with new sage green super-matt doors and panels"),
    ("office-kitchen-after-1", 820, 615, "After: refitted kitchen units with integrated ovens, new mixer tap and stone-look worktop"),
    ("office-kitchen-before-1", 820, 615, "Before: the existing black office kitchen"),
    ("office-kitchen-before-2", 820, 620, "Before: the existing black wall units and worktop"),
]
KITCHEN_WHERE = "Office kitchen refit for a corporate client, 2026"

PLASTIC = [  # own photos: Plastic Plant Extension, Nov 2025 to Oct 2026, client name withheld, people removed; first = cover
    ("plastic-plant-19", 640, 1138, "Inside the finished hall under the curved steel roof"),
    ("plastic-plant-01", 820, 462, "The cleared site next to the existing warehouses, before work started"),
    ("plastic-plant-02", 820, 379, "Reinforced concrete columns up across the site"),
    ("plastic-plant-03", 640, 853, "Column shutters braced and ready for the concrete"),
    ("plastic-plant-04", 640, 1138, "A row of column shutters along the length of the building"),
    ("plastic-plant-05", 640, 853, "Beam formwork going up on the first columns"),
    ("plastic-plant-06", 640, 989, "Props and formwork under the first-floor slab"),
    ("plastic-plant-07", 640, 1303, "Beam reinforcement laid in the slab formwork"),
    ("plastic-plant-08", 640, 796, "Concrete pump pouring the first-floor slab"),
    ("plastic-plant-09", 640, 1136, "Face-brick walls starting between the columns"),
    ("plastic-plant-10", 820, 336, "Face-brick infill walls with window openings"),
    ("plastic-plant-11", 820, 504, "Curved roof trusses lifted onto the first floor at sunset"),
    ("plastic-plant-12", 820, 461, "Curved steel trusses standing on the concrete frame"),
    ("plastic-plant-13", 820, 461, "The curved steel roof structure seen across the garden"),
    ("plastic-plant-14", 640, 1138, "Roof trusses and steel columns over the face-brick ground floor"),
    ("plastic-plant-15", 640, 1138, "Roof sheeting going on over the curved trusses"),
    ("plastic-plant-16", 640, 1138, "Side cladding complete above the face-brick walls"),
    ("plastic-plant-17", 640, 1138, "Steel arms for the front canopy being fixed"),
    ("plastic-plant-18", 640, 1138, "The finished front canopy over the loading entrance"),
    ("plastic-plant-20", 820, 461, "The finished hall with high-bay lights on"),
    ("plastic-plant-21", 640, 1138, "The finished building seen across the garden"),
    ("plastic-plant-22", 640, 1138, "The finished side wall: face brick below, cladding above"),
    ("plastic-plant-23", 640, 1138, "The finished building at night with the new floodlights on"),
]
PLASTIC_WHERE = "Plastic Plant Extension, Gauteng, November 2025 to October 2026"

CANOPY = [  # own photos: Canopy Extension on an existing warehouse, Sep to Dec 2026, client name withheld, people removed; first = cover
    ("canopy-ext-01", 820, 461, "The finished canopy over the loading bays, seen from the yard"),
    ("canopy-ext-02", 820, 332, "The existing loading bays before work started"),
    ("canopy-ext-03", 640, 1138, "The loading bay wall opened up for the new canopy"),
    ("canopy-ext-04", 640, 851, "A fabricated steel bracket, ready for installation"),
    ("canopy-ext-05", 640, 851, "A painted steel section with bolt holes, ready to go up"),
    ("canopy-ext-06", 640, 1458, "The first steel beam lifted by crane"),
    ("canopy-ext-07", 640, 1138, "Steel frames going up with the crane standing by"),
    ("canopy-ext-08", 640, 1356, "A steel frame hoisted into position against the warehouse wall"),
    ("canopy-ext-09", 820, 461, "The canopy steel frame going up on the crane"),
    ("canopy-ext-10", 820, 461, "The full steel frame in place over the loading bays"),
    ("canopy-ext-11", 640, 1138, "The frame at sunset, ready for roof sheeting"),
    ("canopy-ext-12", 640, 1138, "The first roof sheets fixed at the canopy edge"),
    ("canopy-ext-13", 640, 1138, "Roof sheeting nearly complete, seen from below"),
    ("canopy-ext-14", 820, 461, "The roofed canopy seen from the side"),
    ("canopy-ext-15", 820, 461, "The finished canopy over the brick building"),
    ("canopy-ext-16", 640, 1138, "The finished canopy from below, above the roller shutter doors"),
]
CANOPY_WHERE = "Canopy Extension, Gauteng, September to December 2026"

SILO = [  # own photos: silo painting on a plant tower, client name withheld, people removed; first = cover
    ("silo-painting-01", 640, 827, "The three silos on the tower in their new grey coat"),
    ("silo-painting-02", 640, 1138, "Scaffolding going up around the first silo"),
    ("silo-painting-03", 640, 1138, "The silo fully scaffolded, ready for preparation"),
    ("silo-painting-04", 640, 1293, "Red oxide primer going on over the old steel"),
    ("silo-painting-05", 640, 1138, "Red oxide primer done on the silos"),
    ("silo-painting-06", 820, 461, "The grey top coat going on over the primer"),
    ("silo-painting-07", 820, 461, "A silo finished in grey, with the next one waiting"),
    ("silo-painting-08", 640, 1138, "Stripping the scaffolding from the first finished silo"),
    ("silo-painting-09", 640, 1138, "The last scaffolding coming down"),
    ("silo-painting-10", 640, 738, "A finished silo on the tower"),
]
SILO_WHERE = "Industrial Silo Coating, Gauteng, October 2026"

TANK = [  # own photos: 2024 tank farm, client name withheld, people and logos removed; first = cover
    ("tank-farm-01", 820, 615, "The completed tank farm seen from above, with the storage tanks inside the bund walls"),
    ("tank-farm-02", 820, 461, "The reinforced concrete bund wall under construction around the storage tanks"),
    ("tank-farm-03", 640, 853, "A storage tank on its concrete plinth inside the bund"),
    ("tank-farm-04", 640, 853, "A storage tank finished in a grey protective coating"),
    ("tank-farm-05", 640, 1138, "Grey-coated storage tanks inside the bunded area"),
    ("tank-farm-06", 640, 853, "The red-coated storage tanks on their plinths"),
]
TANK_WHERE = "Industrial Tank Farm, Gauteng, 2024"

WH_ELECTRICAL = [  # own photos: new warehouse electrical installation (December 2026)
    ("warehouse-electrical-1", 820, 461, "High-bay lights suspended from the warehouse steel roof structure"),
    ("warehouse-electrical-2", 640, 1138, "New distribution board with isolator and circuit breakers"),
    ("warehouse-electrical-3", 640, 1138, "Distribution board mounted on the warehouse wall with the supply cable connected"),
]
WH_ELECTRICAL_WHERE = "Industrial Warehouse Development: electrical installation, December 2026"


def electrical_block():
    points = ["New power supply to the warehouse", "Distribution board with isolator and circuit breakers", "High-bay lighting fixed to the steel structure", "Electrical plug points"]
    return f"""<div class="elec" id="electrical" aria-labelledby="el-h">
   <div class="elec-intro">
    <div class="elec-text">
     <span class="kicker">Electrical installation</span>
     <h3 id="el-h">Power supply, distribution and lighting</h3>
     <p class="lead">We installed a new electrical supply to the warehouse, together with a distribution board, high-bay lighting and plug points, all carried out as part of the turnkey contract.</p>
     <ul class="jobs">{"".join(f"<li>{e(x)}</li>" for x in points)}</ul>
    </div>
    <div class="elec-video"><video id="el-video" muted playsinline loop controls preload="none" poster="img/warehouse-electrical-poster.jpg" aria-label="Video of the new warehouse electrical installation, with high-bay lights fixed to the steel structure"><source src="video/warehouse-electrical.mp4" type="video/mp4"></video></div>
   </div>
   {shots(WH_ELECTRICAL, WH_ELECTRICAL_WHERE)}
  </div>"""


def onsite_band():
    return f"""<section class="band band--soft onsite" id="on-site" aria-labelledby="wh-h">
 <div class="wrap">
  <div class="onsite-grid">
   <div class="reel"><video id="wh-video" muted playsinline loop controls preload="none" poster="img/warehouse-video-poster.jpg" aria-label="Progress video of the new warehouse"><source src="video/warehouse-progress.mp4" type="video/mp4"></video></div>
   <div class="onsite-text">
    <span class="kicker">Completed: turnkey project</span>
    <h2 id="wh-h">Industrial Warehouse Development</h2>
    <p class="lead">Work started on 1 November 2026 and the warehouse was completed in December 2026. The scope included a portal frame steel structure, a power-floated concrete floor inside the warehouse and paving outside.</p>
    <p>The progress video documents the early stages, from site clearance to the completed floor slab and paving. The finished building has green roof sheeting and side cladding on a face-brick plinth, ventilation louvres, translucent light sheets, a roller shutter door, floodlights and a full electrical installation.</p>
    <p class="client-line"><b>Client:</b> name withheld at the client's request.</p>
    <ul class="jobs">{"".join(f"<li>{e(x)}</li>" for x in ["Earthworks and levelling", "Foundations and boundary wall", "Compacted base and plastic under the slab", "Power-floated concrete floor", "Portal frame steel structure", "Roof sheeting and side cladding", "Paving outside", "Electrical supply, high-bay lighting and plug points", "Roller shutter door with access door", "External floodlights"])}</ul>
   </div>
  </div>
  <div class="head" style="margin-top:56px"><h3>The finished warehouse</h3><p>Tap a photo to view it.</p></div>
  {shots(WH_DONE, WH_WHERE)}
  <div class="head" style="margin-top:56px"><h3>Progress photos</h3><p>From site clearance to the finished building.</p></div>
  {shots(WAREHOUSE, WH_WHERE)}
  {electrical_block()}
 </div>
</section>
"""


LEV_CARD = ("levisons-storefront-sm.jpg", 820, 615, "Levisons store entrance at Tubatse Crossing Mall", "Turnkey shop fit-out in four weeks", "Client: Levisons. Tubatse Crossing Mall, Burgersfort", "2026")


def img_size(name, fallback):
    """Real pixel size of an image in img/, so width/height attributes always match the file."""
    try:
        from PIL import Image
        return Image.open(os.path.join(ROOT, "img", name)).size
    except Exception:
        return fallback


def shots(items, where="Levisons, Tubatse Crossing Mall: turnkey shop fit-out, November 2026", even=False):
    cells = "".join(f'''<a class="shot" href="img/{f}.jpg" data-lightbox data-caption="{e(alt)}. {e(where)}."><img src="img/{f}-sm.jpg" alt="{e(alt)}" width="{img_size(f + "-sm.jpg", (w, h))[0]}" height="{img_size(f + "-sm.jpg", (w, h))[1]}" loading="lazy"></a>''' for f, w, h, alt in items)
    return f'<div class="shots{" shots--even" if even else ""}">{cells}</div>'


CLIENTS = ["City of Ekurhuleni", "City of Tshwane", "City of Johannesburg", "Department of Public Works", "Department of Transport",
           "Department of Environmental Affairs", "Gauteng Department of Education", "Gauteng Department of Infrastructure Development",
           "DBSA", "Johannesburg Development Agency", "JOSHCO", "Ekurhuleni West TVET College", "Bliss Brands", "Crownmed Day Hospital",
           "Voith", "Norym Properties"]

# ---------------------------------------------------------------- icons
ICONS = {
    "pipe": '<path d="M4 4v6h6"/><path d="M10 10h4a4 4 0 0 1 4 4v6"/><path d="M15 20h6"/><path d="M4 7h3"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/>',
    "roof": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M12 14c-1.5 2-1.5 3 0 4 1.5-1 1.5-2 0-4z"/>',
    "tool": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
    "reno": '<path d="M3 21h18"/><path d="M5 21V8l7-5 7 5v13"/><path d="M9 21v-6h6v6"/>',
    "crane": '<path d="M2 21h20"/><path d="M6 21V3l12 4"/><path d="M6 7h12"/><path d="M16 7v5"/><rect x="14" y="12" width="4" height="3"/>',
    "build": '<path d="M2 21h20"/><path d="M4 21V10h7v11"/><path d="M11 21V4h9v17"/><path d="M14 8h3M14 12h3M14 16h3M7 14h1"/>',
    "calc": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8"/><path d="M8 11h2M14 11h2M8 15h2M14 15h2M8 19h2M14 19h2"/>',
    "wa": '<path d="M21 11.5a8.4 8.4 0 0 1-12.4 7.4L3 21l2.1-5.4A8.4 8.4 0 1 1 21 11.5z"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "chev": '<path d="M6 9l6 6 6-6"/>',
    "chevr": '<path d="M9 6l6 6-6 6"/>',
    "shop": '<path d="M4 4h16l1.5 5H2.5z"/><path d="M2.5 9a3.2 3.2 0 0 0 6.3 0 3.2 3.2 0 0 0 6.4 0 3.2 3.2 0 0 0 6.3 0"/><path d="M4 12v8h16v-8"/><path d="M10 20v-5h4v5"/>',
}


def icon(name, stroke="currentColor", width="2"):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


# ---------------------------------------------------------------- services
SERVICES = [
    dict(slug="plumbing", short="Plumbing", icon="pipe", blurb="Leaks, burst pipes, geysers, drains, bathrooms",
         title="Plumber in Gauteng | Bismilla & Associates",
         desc="Plumbing in Gauteng: leaks, burst pipes, geyser repairs and replacements, blocked drains and bathroom plumbing. Call or WhatsApp 082 321 3329.",
         h1="Plumbing in Gauteng", photo="photo-1676210134190-3f2c0d5cf58d",
         lede="Leaks, burst pipes, geysers, drains and bathrooms, handled by the same team that constructs and maintains buildings across Gauteng.",
         wa="Hi Nawaaz, I need a plumber.", urgent="Burst pipe or leaking geyser? WhatsApp us now.",
         jobs=["Leak detection and repairs", "Burst pipes", "Geyser repairs and replacements", "Blocked drains", "Taps, toilets and showers",
               "Bathroom plumbing for renovations", "New plumbing for extensions and new builds", "Plumbing for complexes and commercial buildings"],
         body=["A burst geyser or a leaking pipe damages ceilings, walls and floors quickly. Send us a photo on WhatsApp and we will advise on the repair and confirm when we can attend.",
               "Geyser installations need a plumbing certificate of compliance. Ask us about the certificate for your job when we quote."],
         related=["rel", "house"]),
    dict(slug="electrical", short="Electrical", icon="bolt", blurb="Faults, DB boards, plugs, lights, COCs",
         title="Electrician in Gauteng | Bismilla & Associates",
         desc="Electrical work in Gauteng: fault finding, DB board upgrades, plugs and lights, and electrical certificates of compliance. Call or WhatsApp 082 321 3329.",
         h1="Electrical work in Gauteng", photo="photo-1621905251189-08b45d6a269e",
         lede="Fault finding, DB boards, plugs and lights, and certificates of compliance, for homes, complexes and businesses.",
         wa="Hi Nawaaz, I need an electrician.", urgent=None,
         jobs=["Fault finding and repairs", "DB board upgrades", "Plugs, switches and lights", "Electrical certificates of compliance (COC)",
               "Wiring for renovations and extensions", "New installations for new builds", "Outdoor and security lighting", "Maintenance for complexes and businesses"],
         body=["Selling a house or finishing a renovation? An electrical certificate of compliance has to be signed by a registered electrician. Tell us what you need and we will arrange it with your quote.",
               "For renovations and new builds, the electrical work is planned and priced with the rest of the job, so the full cost is known upfront."],
         related=["ind"]),
    dict(slug="waterproofing-roofing", short="Waterproofing and roofing", icon="roof", blurb="Roof leaks, flat roofs, damp walls, gutters",
         title="Waterproofing & Roof Repairs Gauteng | Bismilla & Associates",
         desc="Waterproofing and roof repairs across Gauteng: roof leaks, flat roofs, damp walls and gutters, for homes, complexes and commercial buildings. Call or WhatsApp 082 321 3329.",
         h1="Waterproofing and roof repairs across Gauteng", photo="photo-1763665814538-8ba04597286c",
         lede="Roof leaks, flat roofs, damp walls and gutters, repaired before the next storm.",
         wa="Hi Nawaaz, I have a roof leak.", urgent="Roof leak? WhatsApp us now.",
         jobs=["Roof leak repairs", "Flat roof waterproofing", "Damp and rising damp in walls", "Gutters and downpipes",
               "Roof sheeting and tile repairs", "Waterproofing for balconies and parapets", "Roof checks before the rainy season", "Waterproofing for complexes and municipal buildings"],
         body=["Gauteng’s summer rains run to about March, so this is when roof leaks are most common. Send us photos of the leak or the damp patch on WhatsApp and we will recommend the right repair.",
               "We have done waterproofing for the City of Ekurhuleni, including the Brakpan civic centre, as well as for homes and complexes."],
         related=["maint"]),
    dict(slug="maintenance-repairs", short="Maintenance and repairs", icon="tool", blurb="Painting, tiling, ceilings, doors, paving",
         title="Home Maintenance & Repairs Gauteng | Bismilla & Associates",
         desc="Maintenance and repairs in Gauteng: painting, tiling, ceilings, doors, carpentry, paving and general repairs. Call or WhatsApp 082 321 3329.",
         h1="Maintenance and repairs in Gauteng", photo="photo-1482731215275-a1f151646268",
         lede="Painting, tiling, ceilings, doors, carpentry, paving and general repairs, carried out to a professional standard by one team.",
         wa="Hi Nawaaz, I need maintenance work done.", urgent=None,
         jobs=["Interior and exterior painting", "Tiling", "Ceilings and cornices", "Doors, locks and windows", "Carpentry",
               "Paving", "Repairs before selling or letting", "Planned maintenance visits"],
         body=["We take on repairs of every size. Send us a list of everything that needs attention on WhatsApp, and we will provide one consolidated quote.",
               "Landlords and sellers: we can do the repairs between tenants or before transfer, so the property is ready on time."],
         related=["maint"]),
    dict(slug="renovations-extensions", short="Renovations and extensions", icon="reno", blurb="Kitchens, bathrooms, rooms, garages, walls",
         title="Home Renovations & Extensions Gauteng | Bismilla & Associates",
         desc="Renovations and extensions in Gauteng: kitchens, bathrooms, extra rooms, garages and boundary walls, costed by a quantity surveyor. Call or WhatsApp 082 321 3329.",
         h1="Renovations and extensions in Gauteng", photo="photo-1618832515490-e181c4794a45",
         lede="Kitchens, bathrooms, extra rooms, garages and boundary walls, planned, costed and built by one team.",
         wa="Hi Nawaaz, I'm planning a renovation.", urgent=None,
         jobs=["Kitchen renovations", "Bathroom renovations", "Extra rooms and second storeys", "Garages and carports",
               "Boundary walls", "Plans and council approval", "Costing by a quantity surveyor", "Project management to handover"],
         body=["Renovations often exceed their budget when the full scope is not costed at the outset. Ours are costed by a registered quantity surveyor, so you know the price before we start.",
               "We handle the plans and approvals, the building, the plumbing and electrical work, and the finishes, so you deal with one team."],
         related=["rel"]),
    dict(slug="new-builds-turnkey", short="New builds and turnkey", icon="crane", blurb="Plans, approval, costing, building, handover",
         title="Turnkey Construction & Building Contractor Gauteng | Bismilla & Associates",
         desc="Turnkey construction in Gauteng: plans by our architects, council approval, QS costing, project management, building and handover. Call or WhatsApp 082 321 3329.",
         h1="New builds and turnkey projects", photo="photo-1767926190150-219df0f0640f",
         lede="From plans to handover: architects, council approval, quantity surveying, project management and building, all under one roof.",
         wa="Hi Nawaaz, I'd like to discuss a new build.", urgent=None,
         jobs=["Plans by our architects", "Council approval", "Costing and bills of quantities", "Project management",
               "Building and civil work", "Handover and final account", "Houses and apartments", "Warehouses, factories and masjids"],
         body=["Since 2017 we have delivered full turnkey projects, with a professional team of consultants and skilled artisans.",
               "Recent turnkey projects include Masjidul Muslimeen in Mackenzie Park, built for Mifta ul Khair, and warehouses, roads and a plant extension for Bliss Brands. We also project-managed the new masjid in Rustenburg."],
         related=["tk"]),
    dict(slug="shopfitting", short="Shopfitting", icon="shop", blurb="Shops and stores, fitted out and ready to trade",
         title="Shopfitting & Retail Fit-outs | Bismilla & Associates",
         desc="Turnkey shopfitting and retail fit-outs, from white box to opening day: design, ceilings, lighting, display walls, counters and finishes. Recent work: Levisons at Tubatse Crossing Mall (4 weeks) and Thavhani Mall (3 weeks). Call or WhatsApp 082 321 3329.",
         h1="Shopfitting and retail fit-outs", photo="photo-1441986300917-64674bd600d8",
         lede="Turnkey shop fit-outs, from an empty white box to opening day: design, ceilings, lighting, display walls, counters and finishes, by one team.",
         wa="Hi Nawaaz, I need a quote for shopfitting.", urgent=None,
         jobs=["Store design and layout", "Ceilings and bulkheads", "Track lights, downlights and feature lights", "Illuminated display walls and shelving",
               "Cash desks and counters", "Display tables and plinths", "Floor tiling and finishes", "Shopfronts and window displays"],
         body=["In November 2026 we fitted out the Levisons store at Tubatse Crossing Mall in Burgersfort as a turnkey project. We took it from an empty white box to a finished store, ready to trade, in 4 weeks. You can see the photos below.",
               "In December 2026 we fitted out a second Levisons store, at Thavhani Mall in Thohoyandou, in 3 weeks, the same way: from an empty white box to a finished store, ready to trade.",
               "Every fit-out is costed by our quantity surveyor before work starts and planned around your opening date, whether you run a national chain or are opening your first shop."],
         related=["shop"]),
    dict(slug="commercial-complexes", short="Commercial and complexes", icon="build", blurb="Planned maintenance for complexes and businesses",
         title="Body Corporate & Commercial Maintenance Contractor | Bismilla & Associates",
         desc="Planned maintenance for body corporates, complexes, shops, offices, schools, masjids and churches across Gauteng. Call or WhatsApp 082 321 3329.",
         h1="Maintenance for complexes and commercial buildings", photo="photo-1781621194426-36841312de4a",
         lede="Planned maintenance for body corporates, shops, offices, schools, masjids and churches, with one contractor who answers.",
         wa="Hi Nawaaz, I manage a property and need a maintenance contractor.", urgent=None,
         jobs=["Planned maintenance contracts", "Roof and waterproofing checks", "Plumbing and electrical call-outs", "Painting and common-area upkeep",
               "Paving, walls and gates", "Condition reports for trustees", "Quotes for insurance repairs", "Work for schools, masjids and churches"],
         body=["Managing agents and trustees need a contractor who quotes promptly, arrives as scheduled and invoices correctly. We have done maintenance contracts for the City of Ekurhuleni and work for schools, clinics and commercial clients.",
               "Ask us for a free roof and waterproofing condition report for your complex before the rainy season."],
         related=["maint", "ind"]),
    dict(slug="qs-project-management", short="QS and project management", icon="calc", blurb="BOQs, estimates, payment certificates",
         title="Quantity Surveyor Gauteng | BOQs & Project Management | Bismilla & Associates",
         desc="Quantity surveying and project management in Gauteng: bills of quantities, cost estimates, payment certificates and contract administration, by a registered professional QS. Call 082 321 3329.",
         h1="Quantity surveying and project management", photo="photo-1503387837-b154d5074bd2",
         lede="Bills of quantities, cost estimates, payment certificates and contract administration, from a practice that started in quantity surveying in 1965.",
         wa="Hi Nawaaz, I need a quantity surveyor.", urgent=None,
         jobs=["Feasibility and cost advice", "Budget estimates and cost planning", "Bills of quantities", "Tender and contract documents",
               "Contractor selection and tender reports", "Valuations and payment certificates", "Variations and final accounts", "Project management and cash-flow planning"],
         body=["Our principal, Nawaaz Bismilla, holds a BSc in Quantity Surveying from Wits, is registered with the SACQSP (no. 2827) and is a member of the ASAQS. He has worked as a quantity surveyor since 1995.",
               "We have provided quantity surveying on fire stations, police stations, clinics, schools, libraries, social housing and industrial projects for government and private clients."],
         related=["all"]),
]
SVC = {s["slug"]: s for s in SERVICES}

# ---------------------------------------------------------------- shared parts
NAV_PAGES = [("qs-project-management.html", "Quantity surveying"), ("upload-plans.html", "Submit plans"), ("projects.html", "Projects"), ("areas.html", "Areas"), ("about.html", "About"), ("contact.html", "Contact")]


# Google Business Profile links. Fill in once the profile exists (set as environment variables); they then appear in the site's business data and as a review link.
GBP_URL = os.environ.get("GBP_URL", "")            # the business's Google Maps / profile link
GBP_REVIEW_URL = os.environ.get("GBP_REVIEW_URL", "https://g.page/r/CXNIBkvmlsMZEAI/review")  # the "write a review" link from the profile


def org_jsonld():
    data = {
        "@context": "https://schema.org", "@type": "GeneralContractor", "@id": SITE + "/#business",
        "name": "Bismilla & Associates", "legalName": "Bismilla & Associates",
        "description": "Turnkey construction, quantity surveying, project management and maintenance in Boksburg and across Gauteng.",
        "url": SITE + "/", "logo": SITE + "/logo.svg", "image": SITE + "/og-image.png",
        "telephone": PHONE_INTL, "email": EMAIL, "vatID": "433 0165 319", "taxID": "433 0165 319",
        "identifier": "1997/009628/23",
        "address": {"@type": "PostalAddress", "streetAddress": "14 Manie Maritz Street", "addressLocality": "Beyers Park, Boksburg",
                    "addressRegion": "Gauteng", "addressCountry": "ZA"},
        "hasMap": "https://www.google.com/maps?q=14+Manie+Maritz+Street,+Beyers+Park,+Boksburg",
        "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": PHONE_INTL, "email": EMAIL,
                          "areaServed": "ZA", "availableLanguage": ["English"]}],
        "areaServed": [{"@type": "City", "name": n} for n in AREA_NAMES],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday"], "opens": "08:00", "closes": "16:30"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Friday", "opens": "08:00", "closes": "12:00"}],
        "slogan": "From plans to handover",
        "knowsAbout": [s["short"] for s in SERVICES],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["short"], "url": f"{SITE}/{s['slug']}.html"}} for s in SERVICES],
    }
    if GBP_URL:
        data["sameAs"] = [GBP_URL]
    return json.dumps(data, ensure_ascii=False)


_VER = None


def ver():
    """Short fingerprint of the styles, script and data, so browsers never mix old and new files."""
    global _VER
    if _VER is None:
        h = hashlib.sha1()
        for f in ("assets/site.css", "assets/site.js"):
            h.update(open(os.path.join(ROOT, f), "rb").read())
        h.update(json.dumps({"towns": TOWNS, "cats": CATS, "projects": P}).encode())
        _VER = h.hexdigest()[:8]
    return _VER


def head(title, desc, path, extra=""):
    canon = SITE + "/" + ("" if path == "index.html" else path)
    return f"""<!doctype html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<link rel="icon" type="image/png" href="favicon.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://images.unsplash.com">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800;900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
{extra}<link rel="stylesheet" href="assets/site.css?v={ver()}">
<script type="application/ld+json">{org_jsonld()}</script>
</head>
"""


def header(path):
    items = "".join(f'<a href="{s["slug"]}.html"{" aria-current=\"page\"" if path == s["slug"] + ".html" else ""}><b>{e(s["short"])}</b><span>{e(s["blurb"])}</span></a>' for s in SERVICES)
    links = "".join(f'<a href="{href}"{" aria-current=\"page\"" if path == href else ""}>{label}</a>' for href, label in NAV_PAGES)
    return f"""<header class="top" id="top-bar">
 <div class="wrap">
  <a class="brand" href="index.html"><img src="logo.svg" alt="Bismilla &amp; Associates logo" width="104" height="104"><span><span class="brand-name">BISMILLA &amp; ASSOCIATES</span><span class="brand-sub">Turnkey construction &amp; maintenance</span></span></a>
  <div class="top-contact">
   <a class="tc-phone" href="tel:{PHONE_INTL}">{icon("phone")}<span><small>Call or WhatsApp Nawaaz</small><b>{PHONE}</b></span></a>
   <a class="btn btn--yellow" href="contact.html">Get a quote</a>
  </div>
  <button class="menu-btn" id="menu-btn" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  <nav class="nav" id="nav" aria-label="Main">
   <div class="dd"><button class="dd-btn" type="button" aria-expanded="false" aria-controls="dd-panel">Services {icon("chev")}</button><div class="dd-panel" id="dd-panel">{items}</div></div>
   {links}
   <a class="btn btn--yellow nav-call" href="tel:{PHONE_INTL}">Call {PHONE}</a>
  </nav>
 </div>
</header>
"""


def trust():
    return """<section class="trust" aria-label="Why choose us">
 <div class="wrap">
  <div><b>QS since 1995</b><span>Every job priced by a quantity surveyor</span></div>
  <div><b>Since 1965</b><span>Our practice’s roots in the built environment</span></div>
  <div><b>Registered QS</b><span>SACQSP no. 2827, BSc QS (Wits)</span></div>
  <div><b>B-BBEE</b><span>Level 1 contributor</span></div>
 </div>
</section>
"""


def job_options(selected=""):
    opts = ["Not sure yet"] + [s["short"] for s in SERVICES]
    return "".join(f'<option{" selected" if o == selected else ""}>{e(o)}</option>' for o in opts)


REVIEWS = [  # quoted word for word from Google reviews (screenshot, Dec 2026); first name and initial only
    ("Faadil C.", "Excellent service from start to finish. Professional, reliable and committed to delivering quality workmanship."),
    ("Rifick B.", "Always on point… timing is everything."),
    ("Muhammed I.", "Excellent service and always very helpful. Highly recommend."),
    ("Huzaifa S.", "Exceptional service. Highly recommend."),
    ("Atif A.", "Friendly people. Excellence service."),
    ("Sulayman C.", "Nawaaz is a wealth of knowledge, they really go above and beyond."),
]
GOOGLE_REVIEWS_URL = "https://g.page/r/CXNIBkvmlsMZEAI/review"


def reviews_band():
    cards = "".join(f'<figure class="rev-card"><blockquote>&ldquo;{e(q)}&rdquo;</blockquote><figcaption>{e(n)} <span class="rev-src">on Google</span></figcaption></figure>' for n, q in REVIEWS)
    return f"""<section class="band band--soft" aria-labelledby="rev-h">
 <div class="wrap">
  <div class="head"><h2 id="rev-h">What our clients say</h2><p>Reviews from our Google Business Profile, quoted word for word.</p></div>
  <div class="rev-grid">{cards}</div>
  <p class="also"><a class="btn btn--line" href="{GOOGLE_REVIEWS_URL}" rel="noopener">Read all our reviews on Google</a></p>
 </div>
</section>
"""

def quote_band(job="", bg="photo-1581006867287-9f90a3f3a8b0", heading="Get a quote", intro="Tell us about your project. Send photos on WhatsApp and we will respond with a proposed approach and a quotation."):
    return f"""<section class="band quote" id="quote" style="background-image:url('{img(bg)}')" aria-labelledby="quote-h">
 <div class="wrap">
  <div>
   <div class="head"><h2 id="quote-h">{e(heading)}</h2><p>{e(intro)}</p></div>
   <div class="reach">
    <div><span class="k">Call or WhatsApp Nawaaz Bismilla</span><a class="v big" href="tel:{PHONE_INTL}">{PHONE}</a></div>
    <div><span class="k">Email</span><a class="v" href="mailto:{EMAIL}">{EMAIL}</a></div>
    <div><span class="k">Office</span><address class="v">{ADDRESS}</address><a class="v map-link" href="https://www.google.com/maps/search/?api=1&amp;query=14+Manie+Maritz+Street+Beyers+Park+Boksburg">Open in Google Maps</a></div>
   </div>
  </div>
  {quote_form(job)}
 </div>
</section>
"""


def quote_form(job=""):
    return f"""<form class="form quote-form">
   <h3>Request a quote</h3>
   <div class="row"><div class="field"><label for="q-name">Your name</label><input id="q-name" name="name" type="text" autocomplete="name" required></div>
   <div class="field"><label for="q-phone">Phone number</label><input id="q-phone" name="phone" type="tel" autocomplete="tel" required></div></div>
   <div class="row"><div class="field"><label for="q-suburb">Suburb</label><input id="q-suburb" name="suburb" type="text" autocomplete="address-level2" placeholder="Beyers Park" required></div>
   <div class="field"><label for="q-job">Type of job</label><select id="q-job" name="job">{job_options(job)}</select></div></div>
   <div class="field"><label for="q-msg">What do you need?</label><textarea id="q-msg" name="message" rows="4" placeholder="A short description of the job" required></textarea></div>
   <button class="btn btn--purple" type="submit">{icon("wa")}Send on WhatsApp</button>
   <p class="note">This opens WhatsApp with your details ready to send to Nawaaz. You can add photos in the chat.</p>
  </form>"""


def footer(wa_text="Hi Nawaaz, I found you on your website."):
    review_li = f'<li><a href="{GBP_REVIEW_URL}" rel="noopener">Leave us a Google review</a></li>' if GBP_REVIEW_URL else ""
    svc_links = "".join(f'<li><a href="{s["slug"]}.html">{e(s["short"])}</a></li>' for s in SERVICES)
    return f"""<footer class="foot">
 <div class="wrap">
  <div class="foot-col1"><div class="foot-brand"><img src="logo.svg" alt="" width="72" height="72"><div><b>BISMILLA &amp; ASSOCIATES</b>Turnkey construction and maintenance. From plans to handover.</div></div></div>
  <div><h3>Services</h3><ul>{svc_links}</ul></div>
  <div><h3>Company</h3><ul><li><a href="projects.html">Projects</a></li><li><a href="areas.html">Areas we cover</a></li><li><a href="about.html">About us</a></li><li><a href="upload-plans.html">Submit your plans</a></li><li><a href="contact.html">Contact and quote</a></li>{review_li}</ul></div>
  <div><h3>Contact</h3><ul><li><a href="tel:{PHONE_INTL}">{PHONE}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>{ADDRESS}</li></ul></div>
  <div class="legal"><span>© <span data-year>2026</span> Bismilla &amp; Associates. Reg. no. 1997/009628/23, VAT no. 433 0165 319</span><span>Stock video: Mixkit. Stock photos: Unsplash. Map: © OpenStreetMap contributors, © CARTO</span></div>
 </div>
</footer>
<a class="wa-float" href="{wa(wa_text)}" aria-label="WhatsApp Nawaaz"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.6a10.6 10.6 0 0 1-5.4-1.5l-.4-.2-3.9 1 1-3.8-.3-.4A10.6 10.6 0 1 1 16 26.6zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.6.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.6 3.6 0 0 0-1.1 2.7 6.3 6.3 0 0 0 1.3 3.3 14.4 14.4 0 0 0 5.5 4.9c2 .9 2.8.9 3.8.8a3.3 3.3 0 0 0 2.2-1.6 2.7 2.7 0 0 0 .2-1.6c-.1-.1-.3-.2-.7-.4z"/></svg></a>
<dialog class="lightbox" id="lightbox" aria-label="Certificate"><button class="lb-close" type="button" aria-label="Close">×</button><img src="data:," alt=""><p></p></dialog>
<nav class="phone-bar" aria-label="Contact"><a class="pb-call" href="tel:{PHONE_INTL}">{icon("phone")}Call</a><a class="pb-wa" href="{wa(wa_text)}">{icon("wa")}WhatsApp</a></nav>
"""


def scripts(leaflet=False):
    lf = '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>\n' if leaflet else ""
    return f'{lf}<script src="assets/data.js?v={ver()}"></script>\n<script src="assets/site.js?v={ver()}"></script>\n</body>\n</html>\n'


def page(path, title, desc, body, body_class="", wa_text="Hi Nawaaz, I found you on your website.", leaflet=False):
    extra = '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">\n' if leaflet else ""
    out = head(title, desc, path, extra) + f'<body class="{body_class}">\n' + header(path) + '<main id="main">\n' + body + '</main>\n' + footer(wa_text) + scripts(leaflet)
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(out)


def banner(crumb, h1, lede, photo, ctas):
    return f"""<section class="banner" style="background-image:url('{img(photo)}')">
 <div class="wrap">
  <p class="crumbs"><a href="index.html">Home</a> / {e(crumb)}</p>
  <h1>{e(h1)}</h1>
  <p class="lede">{e(lede)}</p>
  <div class="ctas">{ctas}</div>
 </div>
</section>
"""


def cta_pair(wa_text):
    return f'<a class="btn btn--yellow" href="{wa(wa_text)}">{icon("wa")}WhatsApp Nawaaz</a><a class="btn btn--ghost" href="tel:{PHONE_INTL}">{icon("phone")}Call {PHONE}</a>'

RUSTENBURG_SHOTS = [  # New masjid, Rustenburg: project management (2025), all photos
    ("masjid-asharah-6", 679, 450, "Masjid Asharah Mubasharah, Rustenburg: project photo 6"),
    ("masjid-asharah-7", 480, 349, "Masjid Asharah Mubasharah, Rustenburg: project photo 7"),
    ("masjid-asharah-8", 615, 820, "Masjid Asharah Mubasharah, Rustenburg: project photo 8"),
    ("masjid-asharah-9", 820, 615, "Masjid Asharah Mubasharah, Rustenburg: project photo 9"),
    ("masjid-asharah-10", 615, 820, "Masjid Asharah Mubasharah, Rustenburg: project photo 10"),
    ("masjid-asharah-11", 820, 379, "Masjid Asharah Mubasharah, Rustenburg: project photo 11"),
    ("masjid-asharah-12", 820, 615, "Masjid Asharah Mubasharah, Rustenburg: project photo 12"),
    ("masjid-asharah-13", 820, 615, "Masjid Asharah Mubasharah, Rustenburg: project photo 13"),
    ("masjid-asharah-14", 615, 820, "Masjid Asharah Mubasharah, Rustenburg: project photo 14"),
    ("masjid-asharah-15", 820, 615, "Masjid Asharah Mubasharah, Rustenburg: project photo 15"),
    ("masjid-asharah-16", 615, 820, "Masjid Asharah Mubasharah, Rustenburg: project photo 16"),
    ("masjid-asharah-17", 820, 615, "Masjid Asharah Mubasharah, Rustenburg: project photo 17"),
    ("masjid-asharah-19", 461, 820, "Masjid Asharah Mubasharah, Rustenburg: project photo 19"),
]


def gallery(items):
    cards = "".join(f'<figure class="work"><img src="img/{f}" alt="{e(alt)}" loading="lazy" width="{img_size(f, (w, h))[0]}" height="{img_size(f, (w, h))[1]}"><figcaption><b>{e(t)}</b><span>{e(where)}</span><span class="yr">{e(y)}</span></figcaption></figure>' for f, w, h, alt, t, where, y in items)
    return f'<div class="gallery">{cards}</div>'


def compare_block():
    return f"""<div class="compare" style="--pos:50%">
   <img src="img/rustenburg-before.jpg" alt="The Rustenburg masjid site during construction" width="615" height="284">
   <img class="after" src="img/rustenburg-after.jpg" alt="The finished Rustenburg masjid" width="528" height="288">
   <span class="tag tag--b">Building site</span><span class="tag tag--a">Handover</span>
   <span class="handle"></span>
   <span class="knob"><svg viewBox="0 0 24 24" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l-6 6 6 6M15 6l6 6-6 6"/></svg></span>
   <input type="range" min="0" max="100" value="50" aria-label="Drag to compare the building site with the finished masjid">
  </div>
  <p class="compare-note">Masjid Asharah Mubasharah, Rustenburg, 2025</p>"""


def schedule(cats_attr="", title="All projects"):
    return f"""<div class="chips" id="chips" role="group" aria-label="Filter projects by type" data-cats="{cats_attr}"></div>
  <div class="list-panel">
   <h3 id="list-title">{e(title)}</h3>
   <table class="sched"><thead><tr><th scope="col">Project</th><th scope="col" class="t">Area</th><th scope="col">Completed</th></tr></thead><tbody id="list-body"></tbody></table>
   <button class="btn btn--line more-btn" id="more-btn" type="button" hidden>Show all projects</button>
  </div>"""


def area_line():
    return f'<p class="area-line">We work across {", ".join(AREA_NAMES[:-1])} and {AREA_NAMES[-1]}. <a href="areas.html">See all the areas we cover</a>.</p>'


def related_list(keys):
    rows = [p for p in P if ("all" in keys) or (p["c"] in keys) or ("tk" in keys and p.get("tk")) or ("pm" in keys and p.get("pm"))]
    rows = sorted(rows, key=lambda p: (p["y"] or "0") if p["y"] != "In progress" else "9999", reverse=True)[:8]
    return '<ul class="related">' + "".join(f'<li>{e(p["n"])}<span>{e(p["y"])}</span></li>' for p in rows) + "</ul>"


SVC_CARDS = "".join(f'<a class="svc-card" href="{s["slug"]}.html"><span class="ic">{icon(s["icon"], width="1.8")}</span><h3>{e(s["short"])}</h3><p>{e(s["blurb"])}</p></a>' for s in SERVICES)

# ---------------------------------------------------------------- home
STAGES = [
    ("s1", "01", "Design", "photo-1503387762-592deb58ef4e", "Your concept is developed into architectural plans and drawings, and taken through council approval so the project is ready to build.", ["Architectural plans", "Drawings", "Approvals"]),
    ("s2", "02", "Cost", "photo-1554224155-8d04cb21cd6c", "A registered quantity surveyor prices every item before you commit, giving you a clear view of the full cost and where the budget is spent.", ["Feasibility", "Cost planning", "Bills of quantities", "Tender documents"]),
    ("s3", "03", "Manage", "photo-1647735282077-c12699af40be", "We manage the programme, contractors and site meetings, and keep you informed with progress reports and cash-flow projections.", ["Project management", "Contractor selection", "Progress reports"]),
    ("s4", "04", "Build", "photo-1535732759880-bbd5c7265e3f", "Construction is delivered from earthworks and slabs through to the final finishes, with valuations at each stage.", ["New buildings", "Extensions", "Civil and structural", "Final account"]),
    ("s5", "05", "Maintain", "photo-1589325999888-06f95cc11f61", "Support continues after handover, with planned and call-out maintenance to keep your building in good working order.", ["Repairs", "Planned maintenance", "Facilities management"]),
]


def qs_band():
    a, b, c = CERT["cert-sacqsp-professional-qs"], CERT["cert-asaqs-member"], CERT["cert-wits-bsc-qs"]
    def card(cls, x):
        return f'<a class="{cls}" href="img/{x["f"]}.jpg" data-lightbox data-caption="{e(cert_caption(x))}"><img src="img/{x["f"]}-sm.jpg" alt="{e(x["alt"])}" width="{x["sw"]}" height="{x["sh"]}" loading="lazy"></a>'
    jobs = ["Cost estimates and budgets", "Bills of quantities", "Tender documents and reports", "Valuations and payment certificates",
            "Variations and final accounts", "Project management"]
    return f"""<section class="band qs-band" aria-labelledby="qs-h">
 <div class="wrap">
  <div>
   <span class="kicker">Where we started</span>
   <h2 id="qs-h">Quantity surveyors since 1965</h2>
   <p class="lead">Our practice was founded in quantity surveying, and our principal, Nawaaz Bismilla, has worked as a quantity surveyor since 1995. We provide QS services on their own, for clients, developers and contractors, as well as on our own projects.</p>
   <ul class="jobs">{"".join(f"<li>{e(j)}</li>" for j in jobs)}</ul>
   <div class="qs-facts">
    <div><b>Registered QS</b><span>SACQSP no. 2827, since 1998</span></div>
    <div><b>BSc QS</b><span>University of the Witwatersrand, 1995</span></div>
    <div><b>ASAQS</b><span>Member no. 3406, since 1994</span></div>
   </div>
   <div class="ctas"><a class="btn btn--yellow" href="qs-project-management.html">Quantity surveying services</a><a class="btn btn--ghost" href="{wa("Hi Nawaaz, I need a quantity surveyor.")}">{icon("wa")}WhatsApp for a QS quote</a></div>
  </div>
  <div>
   <div class="cert-stack">{card("cs-1", a)}{card("cs-2", b)}{card("cs-3", c)}</div>
   <p class="cert-note">Nawaaz Bismilla’s qualifications. Tap a certificate to view it.</p>
  </div>
 </div>
</section>
"""


ENTRIES = [
    ("Repairs", "Leaks, faults and repairs for homes and businesses.", "photo-1676210134190-3f2c0d5cf58d",
     ["plumbing", "electrical", "waterproofing-roofing", "maintenance-repairs", "commercial-complexes"]),
    ("Renovate", "Change or add to what you have: kitchens, bathrooms, extra rooms, garages and boundary walls.", "photo-1618832515490-e181c4794a45",
     ["renovations-extensions"]),
    ("Build turnkey", "A new house, warehouse, school, masjid or shop, from plans to handover.", "photo-1767926190150-219df0f0640f",
     ["new-builds-turnkey", "shopfitting"]),
    ("Cost and manage it", "Quantity surveying and project management for your own project.", "photo-1503387837-b154d5074bd2",
     ["qs-project-management"]),
]


def entry_cards():
    out = []
    for title, text, photo, slugs in ENTRIES:
        links = "".join(f'<li><a href="{k}.html">{e(SVC[k]["short"])}{icon("chevr")}</a></li>' for k in slugs)
        out.append(f'''<div class="entry" style="background-image:url('{img(photo, 1000)}')"><div><h3>{e(title)}</h3><p>{e(text)}</p><ul class="entry-links">{links}</ul></div></div>''')
    return "".join(out)


def home():
    rail = "".join(f'<li><a href="#{sid}" data-stage="{sid}"><span>{int(num)}</span>{t}</a></li>' for sid, num, t, *_ in STAGES)
    stages = "".join(f"""<article class="stage" id="{sid}" style="background-image:url('{img(ph)}')"><div class="wrap"><div class="stage-card"><div class="stage-num" aria-hidden="true">{num}</div><h3>{t}</h3><p>{e(txt)}</p><ul>{"".join(f"<li>{e(x)}</li>" for x in chips)}</ul></div></div></article>""" for sid, num, t, ph, txt, chips in STAGES)
    area_counts = {}
    for p in P:
        if p["t"]:
            area_counts[p["t"]] = area_counts.get(p["t"], 0) + 1
    body = f"""<section class="hero" aria-labelledby="hero-h">
 <video id="hero-video" muted loop playsinline preload="metadata" poster="https://assets.mixkit.co/videos/4010/4010-thumb-720-0.jpg" aria-hidden="true"><source src="https://assets.mixkit.co/videos/4010/4010-720.mp4" type="video/mp4"></video>
 <div class="wrap hero-inner">
  <p class="eyebrow">Quantity surveying and turnkey construction in Gauteng</p>
  <h1 id="hero-h">One call, from minor repairs to complete turnkey projects.</h1>
  <p class="lede">Quantity surveying and project management, plumbing, electrical, waterproofing, maintenance, renovations and new builds. Every project is priced by a registered quantity surveyor and managed through a single point of contact.</p>
  <div class="ctas">{cta_pair("Hi Nawaaz, I found you on your website.")}</div>
 </div>
 <div class="counters" aria-label="At a glance">
  <div class="wrap">
   <div class="counter"><b><span data-count="years">61</span><small>+</small></b><span>Years since our practice began</span></div>
   <div class="counter"><b><span data-count="projects">{len(P)}</span><small>+</small></b><span>Projects on record</span></div>
   <div class="counter"><b><span data-count="qs">1995</span></b><span>Our principal QS since</span></div>
   <div class="counter"><b>Level 1</b><span>B-BBEE contributor</span></div>
  </div>
 </div>
</section>

<section class="band" aria-labelledby="need-h">
 <div class="wrap">
  <div class="head head--center"><h2 id="need-h">How can we help?</h2><p>Select the type of work, then the service you need.</p></div>
  <div class="entries">{entry_cards()}</div>
 </div>
</section>

{trust()}
{qs_band()}
<section class="band" style="padding-bottom:70px" aria-labelledby="story-h">
 <div class="wrap head head--center">
  <span class="kicker">Turnkey since 2017</span>
  <h2 id="story-h">From plans to handover, step by step</h2>
  <p>For larger projects, we manage every stage, from the first drawing to handover.</p>
 </div>
</section>
<section class="story" aria-label="The five stages of a turnkey project">
 <nav class="rail" aria-label="Project stages"><ol>{rail}</ol></nav>
 {stages}
</section>


{home_projects()}

<section class="band" aria-labelledby="areas-h">
 <div class="wrap">
  <div class="head"><h2 id="areas-h">Areas we cover</h2><p>Based in Beyers Park, Boksburg, serving clients across Gauteng.</p></div>
  <ul class="area-list">{"".join(f'<li>{e(n)}{f"<span>{area_counts[k]} project{'s' if area_counts[k] != 1 else ''}</span>" if k and area_counts.get(k) else ""}</li>' for n, k in AREAS)}</ul>
  <p class="also"><a class="btn btn--line" href="areas.html">See the project map</a></p>
 </div>
</section>

{reviews_band()}
{quote_band()}"""
    page("index.html", "Bismilla & Associates | Quantity Surveying, Construction & Maintenance in Gauteng",
         "One call, from minor repairs to complete turnkey projects. Quantity surveying, project management, plumbing, electrical, waterproofing, maintenance, renovations and turnkey construction in Gauteng. Call or WhatsApp 082 321 3329.",
         body, body_class="home")


# ---------------------------------------------------------------- service pages
def service_page(s):
    urgent = f'<section class="urgent" aria-label="Urgent help"><div class="wrap"><p>{e(s["urgent"])}</p><a href="{wa(s["wa"])}">WhatsApp {PHONE}</a></div></section>\n' if s["urgent"] else ""
    jobs = "".join(f"<li>{e(j)}</li>" for j in s["jobs"])
    paras = "".join(f"<p>{e(p)}</p>" for p in s["body"])
    others = "".join(f'<a class="svc-card" href="{o["slug"]}.html"><span class="ic">{icon(o["icon"], width="1.8")}</span><h3>{e(o["short"])}</h3><p>{e(o["blurb"])}</p></a>' for o in SERVICES if o["slug"] != s["slug"])
    extra = ""
    if s["slug"] == "qs-project-management":
        extra = f"""<section class="band band--soft" aria-labelledby="qual-h"><div class="wrap"><div class="head"><h2 id="qual-h">Qualifications</h2><p>Nawaaz Bismilla’s degree, professional registration and membership. Tap a certificate to view it.</p></div>{cert_grid()}</div></section>
<section class="band" aria-labelledby="exp-h"><div class="wrap"><div class="head"><h2 id="exp-h">Quantity surveying experience</h2><p>Public and private projects across Gauteng and beyond. Choose a type to filter the list.</p></div>{schedule("all fire police health edu lib house ind rel maint")}</div></section>\n"""
    if s["slug"] == "shopfitting":
        extra = f"""<section class="band band--soft" aria-labelledby="lev-h"><div class="wrap"><div class="head"><h2 id="lev-h">Levisons, Tubatse Crossing Mall</h2><p>A turnkey shop fit-out, from an empty white box to a finished store in 4 weeks. Client: Levisons. Completed November 2026, Burgersfort. Tap a photo to view it.</p></div>{shots(LEVISONS)}</div></section>
<section class="band" aria-labelledby="levth-h"><div class="wrap"><div class="head"><h2 id="levth-h">Levisons, Thavhani Mall</h2><p>A turnkey shop fit-out, from an empty white box to a finished store in 3 weeks. Client: Levisons. Completed December 2026, Thohoyandou. Tap a photo to view it.</p></div>{shots(LEVISONS_TH, THAVHANI_WHERE)}</div></section>\n"""
    if s["slug"] == "new-builds-turnkey":
        extra = f"""<section class="band band--soft" aria-labelledby="tk-h"><div class="wrap"><div class="head"><h2 id="tk-h">Turnkey projects we have delivered</h2></div>{gallery([WH_CARD, LEV_CARD] + GALLERY)}</div></section>\n"""
    body = banner(s["short"], s["h1"], s["lede"], s["photo"], cta_pair(s["wa"])) + urgent + trust() + f"""<section class="band" aria-labelledby="what-h">
 <div class="wrap svc-body">
  <div class="prose">
   <h2 id="what-h">What we do</h2>
   <ul class="jobs">{jobs}</ul>
   <div style="margin-top:28px">{paras}</div>
   {area_line()}
  </div>
  <aside class="side">
   <h2 style="font-size:24px">How it works</h2>
   <ol class="steps3">
    <li><div><b>Send us your requirements</b>WhatsApp a few photos and a short description, or call.</div></li>
    <li><div><b>Get a clear quote</b>Priced in detail by a quantity surveyor, so the cost is clear from the start.</div></li>
    <li><div><b>We carry out the work</b>One team on site, from start to finish.</div></li>
   </ol>
   <h2 style="font-size:24px;margin-top:40px">Related projects</h2>
   {related_list(s["related"])}
  </aside>
 </div>
</section>
{extra}<section class="band{"" if extra.rstrip().splitlines()[-1:] and "band--soft" in extra.rstrip().splitlines()[-1] else " band--soft"}" aria-labelledby="more-h"><div class="wrap"><div class="head"><h2 id="more-h">Other services</h2></div><div class="svc-grid">{others}</div></div></section>
{quote_band(s["short"])}
"""
    page(s["slug"] + ".html", s["title"], s["desc"], body, wa_text=s["wa"])


# ---------------------------------------------------------------- projects, areas, about, contact
WITHHELD = "Name withheld at the client's request"
_pl = [x for x in PLASTIC if x[0] == "plastic-plant-11"] + [x for x in PLASTIC if x[0] != "plastic-plant-11"]  # sunset photo first = cover

PROJECTS = [  # newest first. One entry per project: a cover card on projects.html and its own page, project-<slug>.html
    dict(slug="new-warehouse", title="Industrial Warehouse Development", tag="New build", where="", when="November to December 2026", client=WITHHELD,
         cover=("warehouse-done-front-sm.jpg", 820, 379), alt="The completed warehouse with green cladding, a face-brick plinth and new paving",
         blurb="Turnkey construction of a new industrial warehouse, completed in December 2026: steel structure, power-floated floor, paving and electrical.",
         text=["Construction of a new industrial warehouse, delivered as a turnkey project. Work started on 1 November 2026 and the building was completed in December 2026.",
               "The warehouse is a portal frame steel structure with green roof sheeting and side cladding on a face-brick plinth, a power-floated concrete floor and paving outside. It has ventilation louvres, translucent light sheets, a roller shutter door, floodlights and a full electrical installation."],
         scope=["Earthworks and levelling", "Foundations and boundary wall", "Compacted base and plastic under the slab", "Power-floated concrete floor",
                "Portal frame steel structure", "Roof sheeting and side cladding", "Paving outside", "Electrical supply, distribution board, high-bay lighting and plug points",
                "Roller shutter door with access door", "External floodlights"],
         videos=[("warehouse-progress.mp4", "warehouse-video-poster.jpg", "Progress video of the new warehouse, from site clearance to the floor slab and paving", "Progress: site clearance to slab and paving", True),
                 ("warehouse-electrical.mp4", "warehouse-electrical-poster.jpg", "Video of the warehouse electrical installation, with high-bay lights fixed to the steel structure", "Electrical installation", False)],
         photos=WH_DONE + WAREHOUSE + WH_ELECTRICAL, cap=WH_WHERE),
    dict(slug="plastic-plant-extension", title="Plastic Plant Extension", tag="Extension", where="Gauteng", when="November 2025 to October 2026", client=WITHHELD,
         cover=("plastic-plant-11-sm.jpg", 820, 504), alt="Curved roof trusses lifted onto the first floor at sunset",
         blurb="A two-storey extension to a plastic manufacturing plant, with a curved steel roof.",
         text=["Construction of a two-storey extension to a plastic manufacturing plant, taken from a cleared site through to a completed hall.",
               "The scope included concrete columns and a first-floor slab, face-brick walls, a curved steel roof with full cladding, and a steel canopy over the loading entrance."],
         photos=_pl, cap=PLASTIC_WHERE),
    dict(slug="industrial-silo-coating", title="Industrial Silo Coating", tag="Protective Coatings", where="Gauteng", when="October 2026", client=WITHHELD,
         cover=("silo-painting-01-sm.jpg", 640, 827), alt="The three silos on the tower in their new grey coat",
         blurb="Surface preparation and protective coating of steel silos on an industrial plant tower.",
         text=["Surface preparation and repainting of the steel storage silos on an industrial plant tower, completed within two weeks."],
         scope=["Erection of access scaffolding around each silo, working at height",
                "Cleaning and preparation of the steel silo shells",
                "Application of a red oxide primer coat",
                "Application of a grey top coat",
                "Dismantling of the scaffolding silo by silo as each was completed"],
         photos=SILO, cap=SILO_WHERE),
    dict(slug="canopy-extension", title="Canopy Extension", tag="Extension", where="Gauteng", when="September to December 2026", client=WITHHELD,
         cover=("canopy-ext-01-sm.jpg", 820, 461), alt="The finished canopy over the loading bays",
         blurb="A new structural steel canopy over the loading bays of an existing warehouse.",
         text=["Construction of a new steel canopy over the loading bays of an existing warehouse.", "The structural steel was fabricated and installed, with each frame lifted into position by crane, and the canopy was then finished with roof sheeting."],
         photos=CANOPY, cap=CANOPY_WHERE),
    dict(slug="warehouse-renovation", title="Industrial Warehouse Renovation", tag="Refurbishment", where="Gauteng", when="May to June 2026", client=WITHHELD,
         cover=("warehouse-reno-01-sm.jpg", 820, 615), alt="Warehouse interior with the new grated steel mezzanine and staircase",
         blurb="A complete turnkey renovation of an industrial warehouse, from bulk earthworks to final finishes.",
         text=["Complete renovation of an existing industrial warehouse, delivered as a turnkey project between May and June 2026.",
               "The external works included bulk earthworks, a large retaining wall, ramped paving, a bulletproof guardhouse, perimeter security fencing, a borehole and a solar power installation, together with a new pump house and ICV chamber for the fire sprinkler system.",
               "Inside the building, a grated steel mezzanine was constructed on new column bases, with a steel staircase and steel balustrading, and with lighting and cable trays installed beneath it. A fire sprinkler system, a drywall partition and evaporative cooling were also installed, together with new ablution facilities.",
               "The video follows the project from the initial excavation through to completion."],
         scope=["Bulk earthworks, excavation and site levelling", "Construction of a large retaining wall", "New ramped paving to the external areas",
                "Bulletproof guardhouse at the main entrance", "ClearVu perimeter security fencing", "Borehole installation",
                "Fire sprinkler installation, including the concrete tank plinth",
                "Construction of the sprinkler pump house and ICV (installation control valve) chamber", "Grated steel mezzanine: excavated column bases, steel columns, main beams and cross beams, with a steel grated floor",
                "Steel staircase and steel balustrading around the mezzanine",
                "Lighting beneath the mezzanine, installed on new cable trays",
                "Large drywall partition dividing the warehouse into two sections", "Evaporative cooling system", "Solar power installation",
                "New ablution facilities with tiled walls and showers"],
         video=("warehouse-renovation.mp4", "warehouse-reno-video-poster.jpg", "Aerial video of the industrial warehouse renovation, from the initial excavation to completion"),
         photos=[("warehouse-reno-01", 820, 615, "Warehouse interior with the new grated steel mezzanine, staircase, sprinkler pipework and evaporative cooling duct"),
                 ("warehouse-reno-02", 820, 615, "Area beneath the grated mezzanine, with the new lighting"),
                 ("warehouse-reno-03", 615, 820, "Drywall partition dividing the warehouse into two sections"),
                 ("warehouse-reno-04", 615, 820, "Bulletproof guardhouse at the main entrance, with new paving"),
                 ("warehouse-reno-05", 615, 820, "Guardhouse entrance with a bulletproof viewing window"),
                 ("warehouse-reno-06", 820, 615, "Aerial view of the site"),
                 ("warehouse-reno-07", 615, 820, "New ablution facility with tiled walls and vanity units"),
                 ("warehouse-reno-08", 615, 820, "Wash basins, mirror and dispensers"),
                 ("warehouse-reno-09", 615, 820, "Vanity unit with a paper towel dispenser"),
                 ("warehouse-reno-10", 615, 820, "Tiled shower with a rain shower head"),
                 ("warehouse-reno-11", 615, 820, "Toilet cubicle"),
                 ("warehouse-reno-12", 615, 820, "Toilet with a bidet spray"),
                 ("warehouse-reno-13", 615, 820, "Second tiled shower"),
                 ("warehouse-reno-14", 591, 1215, "Steel fixing for the reinforced concrete plinth of the fire sprinkler water tanks"),
                 ("warehouse-reno-15", 591, 1215, "Reinforcement fixed in the excavation for the fire tank plinth"),
                 ("warehouse-reno-16", 591, 1215, "Steel fixing to the fire tank plinth complete, ready for the concrete pour")],
         cap="Industrial Warehouse Renovation, Gauteng, May to June 2026"),
    dict(slug="industrial-tank-farm", title="Industrial Tank Farm", tag="Civil Works", where="Gauteng", when="2024", client=WITHHELD,
         cover=("tank-farm-01-sm.jpg", 820, 615), alt="The completed tank farm seen from above, with the storage tanks inside the bund walls",
         blurb="Construction of a bunded tank farm for bulk liquid storage, from bulk earthworks to the final coatings.",
         text=["Construction of a bunded tank farm for bulk liquid storage tanks at an industrial plant, completed in 2024.",
               "The works included bulk earthworks, a reinforced concrete tank plinth, reinforced concrete bund walls for spill containment, and the protective coating of the bund walls and the steel storage tanks."],
         scope=["Bulk earthworks and preparation of the tank farm area",
                "Steel fixing and casting of the reinforced concrete tank plinth",
                "Steel fixing and casting of the reinforced concrete bund walls for spill containment",
                "Painting of the bund walls",
                "Surface preparation and protective coating of the steel storage tanks"],
         photos=TANK, cap=TANK_WHERE),
    dict(slug="levisons-thavhani-mall", title="Levisons, Thavhani Mall", tag="Shopfitting", where="Thohoyandou, Limpopo", when="December 2026", client="Levisons",
         cover=("levisons-thavhani-01-sm.jpg", 820, 615), alt="Levisons store interior with ring pendant lights and display walls",
         blurb="A turnkey shop fit-out, from white box to a fully finished store in three weeks.",
         text=["A turnkey retail fit-out for Levisons, taking an empty white-box unit to a fully finished store in three weeks.", "The store was completed on 4 December 2026 at Thavhani Mall, Thohoyandou."],
         photos=LEVISONS_TH, cap=THAVHANI_WHERE),
    dict(slug="levisons-tubatse-crossing", title="Levisons, Tubatse Crossing Mall", tag="Shopfitting", where="Burgersfort, Limpopo", when="November 2026", client="Levisons",
         cover=("levisons-storefront-sm.jpg", 820, 615), alt="Levisons shopfront with illuminated signage and display windows",
         blurb="A turnkey shop fit-out, from white box to a fully finished store in four weeks.",
         text=["A turnkey retail fit-out for Levisons, taking an empty white-box unit to a fully finished store in four weeks.", "The store was completed in November 2026 at Tubatse Crossing Mall, Burgersfort."],
         photos=LEVISONS, cap="Levisons, Tubatse Crossing Mall: turnkey shop fit-out, November 2026"),
    dict(slug="office-kitchen-refit", title="Office kitchen refit", tag="Refurbishment", where="", when="2026", client=WITHHELD,
         cover=("office-kitchen-after-2-sm.jpg", 820, 615), alt="The refitted office kitchen with sage green doors",
         blurb="A complete office kitchen refit, completed within one week.",
         text=["A complete refit of an existing office kitchen for a corporate client, completed within one week.", "The existing black units were replaced with new super-matt PG Bison boards fitted with Blum hinges, and a new kitchen mixer was installed.", "In the photos, the top row shows the kitchen after the refit and the bottom row shows it before."],
         photos=KITCHEN, cap=KITCHEN_WHERE, even=True),
    dict(slug="rustenburg-masjid", title="New masjid, Rustenburg", tag="Project management", where="Rustenburg", when="2025", client="Masjid Asharah Mubasharah",
         cover=("masjid-asharah-cover.jpg", 765, 573), alt="The new masjid in Rustenburg at sunset",
         blurb="Project management of a new masjid, from start to completion.",
         text=["Full project management of a new masjid in Rustenburg, from start to completion."], special="compare",
         photos=RUSTENBURG_SHOTS, cap="New masjid, Rustenburg: project management, 2025"),
    dict(slug="prayer-room-crownmed", title="Prayer room, Crownmed Day Hospital", tag="New build", where="Fordsburg, Johannesburg", when="2025", client="Crownmed Day Hospital",
         cover=("crownmed-jamaat-khana.jpg", 485, 364), alt="New prayer room with ablution area",
         blurb="Construction of a new prayer room with an ablution area.", text=["Construction of a new prayer room with an ablution area at Crownmed Day Hospital, Fordsburg."],
         single=("crownmed-jamaat-khana.jpg", "New prayer room with ablution area")),
    dict(slug="masjidul-muslimeen", title="Masjidul Muslimeen", tag="New build", where="Mackenzie Park, Benoni", when="2024", client="Mifta ul Khair",
         cover=("masjidul-muslimeen-3.png", 515, 388), alt="Masjidul Muslimeen: front view with minarets",
         blurb="Construction of a new masjid with minarets for Mifta ul Khair.", text=["Construction of a new masjid in Mackenzie Park, Benoni, for Mifta ul Khair, including its minarets and domed prayer hall."],
         files=[("masjidul-muslimeen-3.png", "Front view with a minaret and arched entrance"),
                ("masjidul-muslimeen-4.png", "The front of the masjid with its two minarets"),
                ("masjidul-muslimeen-5.png", "Minaret and arched entrance"),
                ("masjid-mackenzie-park.jpg", "Entrance tower and minaret"),
                ("masjidul-muslimeen-1.png", "Minaret with a blue dome"),
                ("masjidul-muslimeen-2.png", "Inside the prayer hall under the domed ceiling")]),
    dict(slug="benoni-primary-school", title="School block, Benoni Primary", tag="New build", where="Benoni", when="2021", client="Benoni Primary School",
         cover=("benoni-primary.jpg", 346, 462), alt="New face-brick school block",
         blurb="Construction of a new face-brick school block.", text=["Construction of a new face-brick school block for Benoni Primary School."],
         single=("benoni-primary.jpg", "New face-brick school block")),
    dict(slug="willowmoore-secondary-school", title="School block, Willowmoore Secondary", tag="New build", where="Benoni", when="2020", client="Willowmoore Secondary School",
         cover=("willowmoore-secondary.jpg", 634, 308), alt="New school block with a red roof",
         blurb="Construction of a new school block for Willowmoore Secondary School.", text=["Construction of a new school block for Willowmoore Secondary School, finished with a red roof."],
         single=("willowmoore-secondary.jpg", "New school block with a red roof")),
    dict(slug="new-houses", title="New houses", tag="New build", where="", when="2018 and 2019", client="Private clients",
         cover=("new-house.jpg", 346, 462), alt="Modern double-storey house",
         blurb="Modern double-storey homes for private clients.", text=["Construction of modern double-storey houses for private clients, completed in 2018 and 2019."],
         single=("new-house.jpg", "Modern double-storey house")),
]
PROJECT_END = {  # for ordering: end month, or start month if still on site (YYYY-MM)
    "new-warehouse": "2026-12", "levisons-thavhani-mall": "2026-12", "canopy-extension": "2026-12",
    "levisons-tubatse-crossing": "2026-11", "plastic-plant-extension": "2026-10", "industrial-silo-coating": "2026-10", "warehouse-renovation": "2026-06", "office-kitchen-refit": "2026-00",
    "rustenburg-masjid": "2025-00", "industrial-tank-farm": "2024-00", "prayer-room-crownmed": "2025-00", "masjidul-muslimeen": "2024-00",
    "benoni-primary-school": "2021-00", "willowmoore-secondary-school": "2020-00", "new-houses": "2019-00",
}
PROJECTS.sort(key=lambda p: (bool(p.get("live")), PROJECT_END.get(p["slug"], "0")), reverse=True)  # on site now first, then newest
for _p in PROJECTS:
    _p["n"] = len(_p["photos"]) if "photos" in _p else len(_p["files"]) if "files" in _p else 1
    _p["file"] = "project-" + _p["slug"] + ".html"
PTAGS = ["New build", "Extension", "Shopfitting", "Refurbishment", "Project management"]


def p_meta(p):
    return " · ".join(x for x in [p["where"], p["when"]] if x)


def p_card(p, wide=False):
    f, w, h = p["cover"]
    w, h = img_size(f, (w, h))
    live = '<span class="ptag ptag--live">On site now</span>' if p.get("live") else ""
    n = f'{p["n"]} photo{"s" if p["n"] != 1 else ""}'
    return f"""<a class="pcard" href="{p['file']}" data-cat="{e(p['tag'])}"><span class="pcard-img"><img src="img/{f}" alt="{e(p['alt'])}" width="{w}" height="{h}" loading="lazy">{live}<span class="pcount">{n}</span></span><span class="pcard-body"><span class="ptag">{e(p['tag'])}</span><h3>{e(p['title'])}</h3><span class="pmeta">{e(p_meta(p))}</span><span class="pclient"><b>Client:</b> {e(p['client'])}</span><span class="pmore">View project &rarr;</span></span></a>"""


def p_feature(p):
    f, w, h = p["cover"]
    w, h = img_size(f, (w, h))
    return f"""<a class="pfeat" href="{p['file']}" data-cat="{e(p['tag'])}"><img src="img/{f}" alt="{e(p['alt'])}" width="{w}" height="{h}"><span class="pfeat-body"><span><span class="ptag ptag--live">On site now</span> <span class="ptag">{e(p['tag'])}</span></span><h2>{e(p['title'])}</h2><span class="pfeat-text">{e(p['blurb'])} Progress video and {p['n']} photos.</span><span class="pclient"><b>Client:</b> {e(p['client'])}<br><b>When:</b> {e(p['when'])}</span><span class="pmore">Watch the video and see all photos &rarr;</span></span></a>"""


def home_projects():
    """Homepage projects: newest project as a dark feature card, then the next 4. Built from PROJECTS, so it updates itself."""
    f = PROJECTS[0]
    fw, fh = img_size(f["cover"][0], (f["cover"][1], f["cover"][2]))
    if f.get("live"):
        badge, when_k, when_v, more = '<span class="ptag ptag--live">On site now</span>', "Started", f["when"].split(" to ")[0], "See progress photos"
    else:
        badge, when_k, when_v, more = '<span class="ptag ptag--live">Latest project</span>', "Completed", f["when"].split(" to ")[-1], "See all photos"
    facts = f'<div class="qs-facts hp-facts"><div><b>{e(when_v)}</b><span>{when_k}</span></div><div><b>{e(f["tag"])}</b><span>Type of work</span></div><div><b>{f["n"]} photo{"s" if f["n"] != 1 else ""}</b><span>{"Progress so far" if f.get("live") else "On the project page"}</span></div></div>'
    feat = f'<a class="hp-feat" href="{f["file"]}"><img src="img/{f["cover"][0]}" alt="{e(f["alt"])}" width="{fw}" height="{fh}" loading="lazy"><span class="hp-fb"><span>{badge}</span><h3>{e(f["title"])}</h3><span class="hp-blurb">{e(f["blurb"])}</span>{facts}<span class="hp-more">{more} &rarr;</span></span></a>'
    def card(p):
        w, h = img_size(p["cover"][0], (p["cover"][1], p["cover"][2]))
        return f'<a class="hp-card" href="{p["file"]}"><img src="img/{p["cover"][0]}" alt="{e(p["alt"])}" width="{w}" height="{h}" loading="lazy"><span><span class="ptag">{e(p["tag"])}</span><b>{e(p["title"])}</b><small>{e(p["when"])}</small></span></a>'
    return f"""<section class="band band--soft" aria-labelledby="recent-h">
 <div class="wrap">
  <div class="head"><span class="kicker">Our projects</span><h2 id="recent-h">{"On site now, and recently completed" if f.get("live") else "Recently completed projects"}</h2><p>Every project comes with photos and the full scope of work.</p></div>
  {feat}
  <h3 class="hp-sub">Recently completed</h3>
  <div class="hp-cards">{"".join(card(p) for p in PROJECTS[1:5])}</div>
  <p class="hp-all"><a class="btn btn--purple" href="projects.html">View all projects</a></p>
 </div>
</section>"""


def project_page(i, p):
    f, w, h = p["cover"]
    prev_p = PROJECTS[i - 1] if i > 0 else PROJECTS[-1]
    next_p = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else PROJECTS[0]
    facts = [("Client", p["client"]), ("Type of work", p["tag"])]
    if p["where"]:
        facts.append(("Where", p["where"]))
    facts.append(("When", p["when"]))
    dl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in facts)
    wa_msg = f"Hi Nawaaz, I saw your {p['title']} project and I'd like a quote."
    text = "".join(f"<p>{e(t)}</p>" for t in p.get("text", []))
    if p.get("scope"):
        text += '<h3 class="pscope-h">Scope of work</h3><ul class="pscope">' + "".join(f"<li>{e(t)}</li>" for t in p["scope"]) + "</ul>"
    if p.get("special") == "warehouse":
        main = onsite_band()
        about = ""
    else:
        about = f"""<section class="band" aria-labelledby="ab-h"><div class="wrap pgrid"><div class="ptext"><h2 id="ab-h">About the project</h2>{text}</div><aside class="pfacts"><dl>{dl}</dl><a class="btn btn--yellow" href="{wa(wa_msg)}">{icon("wa")}WhatsApp Nawaaz</a></aside></div></section>\n"""
        if p.get("files"):
            cells = "".join(f'<a class="shot" href="img/{ff}" data-lightbox data-caption="{e(fa)}. {e(p["title"])}, {e(p["when"])}."><img src="img/{ff}" alt="{e(fa)}" width="{img_size(ff, (400, 300))[0]}" height="{img_size(ff, (400, 300))[1]}" loading="lazy"></a>' for ff, fa in p["files"])
            body_photos = f'<div class="shots shots--files">{cells}</div>'
        elif p.get("single"):
            sf, salt = p["single"]
            sw, sh = img_size(sf, (p["cover"][1], p["cover"][2]))
            body_photos = f'<div class="shots shots--one"><a class="shot" href="img/{sf}" data-lightbox data-caption="{e(salt)}. {e(p["title"])}, {e(p["when"])}."><img src="img/{sf}" alt="{e(salt)}" width="{sw}" height="{sh}" loading="lazy"></a></div>'
        else:
            body_photos = shots(p["photos"], p["cap"], even=p.get("even", False))
        cmp_ = f'<div class="head" style="margin-top:56px"><h2>Before and after</h2></div>{compare_block()}' if p.get("special") == "compare" else ""
        if p.get("video"):
            vf, vp, va = p["video"]
            about += f"""<section class="band band--dark" aria-labelledby="vid-h"><div class="wrap"><div class="head"><h2 id="vid-h">Video</h2></div><div class="pvideo"><video muted playsinline controls preload="none" poster="img/{vp}" aria-label="{e(va)}"><source src="video/{vf}" type="video/mp4"></video></div></div></section>\n"""
        if p.get("videos"):
            cells = "".join(f'<figure class="pvideo-item"><div class="pvideo{" pvideo--tall" if tall else ""}"><video muted playsinline controls preload="none" poster="img/{vp}" aria-label="{e(va)}"><source src="video/{vf}" type="video/mp4"></video></div><figcaption>{e(vc)}</figcaption></figure>' for vf, vp, va, vc, tall in p["videos"])
            about += f"""<section class="band band--dark" aria-labelledby="vid-h"><div class="wrap"><div class="head"><h2 id="vid-h">Videos</h2></div><div class="pvideos">{cells}</div></div></section>\n"""
        main = about + f"""<section class="band band--soft" aria-labelledby="ph-h"><div class="wrap"><div class="head"><h2 id="ph-h">Photos</h2><p>Tap a photo to view it.</p></div>{body_photos}{cmp_}</div></section>\n"""
    if p.get("special") == "warehouse":
        main = f"""<section class="band"><div class="wrap pgrid"><div class="ptext"><h2>About the project</h2><p>A new industrial warehouse, delivered as a turnkey project. Work started on 1 November 2026 and the building was completed in December 2026.</p></div><aside class="pfacts"><dl>{dl}</dl><a class="btn btn--yellow" href="{wa(wa_msg)}">{icon("wa")}WhatsApp Nawaaz</a></aside></div></section>\n""" + main
    hero = f"""<section class="phero" style="background-image:url('img/{f}')"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / <a href="projects.html">Projects</a> / {e(p['title'])}</p><span class="ptag ptag--live">{e(p['tag'])}</span><h1>{e(p['title'])}</h1><p class="lede">{e(p['blurb'])}</p></div></section>
"""
    nav = f"""<section class="pnav"><div class="wrap"><a href="projects.html">&larr; All projects</a><a href="{next_p['file']}">Next project: {e(next_p['title'])} &rarr;</a></div></section>
"""
    body = hero + main + nav + quote_band()
    page(p["file"], f"{p['title']} | Projects | Bismilla & Associates", f"{p['title']}: {p['blurb']} Client: {p['client']}. {p_meta(p)}. Bismilla & Associates, Boksburg, Gauteng.", body, wa_text=wa_msg)


def projects_page():
    chips = '<div class="chips" id="pchips" role="group" aria-label="Filter projects by type of work"><button class="chip" type="button" data-f="" aria-pressed="true">All</button>' + "".join(f'<button class="chip" type="button" data-f="{e(t)}" aria-pressed="false">{e(t)}</button>' for t in PTAGS) + "</div>"
    cards = "".join(p_card(p) for p in PROJECTS[1:])
    qs_cats = " ".join(c[0] for c in CATS if c[0] != "tk")
    body = banner("Projects", "Our projects", "Quantity surveying on public and private projects across Gauteng and beyond, and the projects we have built, refitted or managed.", "photo-1694521787162-5373b598945c", cta_pair("Hi Nawaaz, I saw your projects and I'd like a quote.")) + f"""<section class="band band--soft" aria-labelledby="pr-h">
 <div class="wrap">
  <div class="head"><h2 id="pr-h">Projects we have done</h2><p>Tap a project to see all its photos and details.</p></div>
  {p_feature(PROJECTS[0])}
  {chips}
  <div class="pgrid-cards" id="pcards">{cards}</div>
 </div>
</section>
<section class="band" aria-labelledby="all-h">
 <div class="wrap">
  <div class="head"><h2 id="all-h">Every project on record</h2><p>Choose a type to filter.</p></div>
  {schedule(qs_cats)}
 </div>
</section>
<section class="band band--soft" aria-labelledby="clients-h">
 <div class="wrap"><div class="head head--center"><h2 id="clients-h">Clients we have worked with</h2><p>Government, municipal and private clients.</p></div>
 <ul class="client-grid">{"".join(f"<li>{e(c)}</li>" for c in CLIENTS)}</ul></div>
</section>
{quote_band()}"""
    page("projects.html", "Projects | Bismilla & Associates, Boksburg", "Quantity surveying and construction projects across Gauteng: warehouses and extensions, shop fit-outs, refurbishments, masjids, schools, fire and police stations, clinics, libraries and housing.", body, body_class="projects-page")
    for i, p in enumerate(PROJECTS):
        project_page(i, p)


def areas_page():
    counts = {}
    for p in P:
        if p["t"]:
            counts[p["t"]] = counts.get(p["t"], 0) + 1
    main = "".join(f'<li>{e(n)}{f"<span>{counts[k]} project{'s' if counts[k] != 1 else ''}</span>" if k and counts.get(k) else ""}</li>' for n, k in AREAS)
    listed = {k for _, k in AREAS if k}
    others = sorted((TOWNS[k][0], c) for k, c in counts.items() if k not in listed)
    other = "".join(f'<li>{e(n)}<span>{c} project{"s" if c > 1 else ""}</span></li>' for n, c in others)
    body = banner("Areas we cover", "Areas we cover", "Based in Beyers Park, Boksburg. We work across Gauteng, and further afield for bigger projects.", "photo-1636706519609-988babca3dd5", cta_pair("Hi Nawaaz, do you work in my area?")) + f"""<section class="band" aria-labelledby="cover-h">
 <div class="wrap">
  <div class="head"><h2 id="cover-h">Where we work</h2><p>Nearest first. If your suburb is not listed, ask us: we regularly work further afield.</p></div>
  <ul class="area-list">{main}</ul>
  <h3 style="margin-top:48px;font-size:20px">We have also worked in</h3>
  <ul class="area-list" style="margin-top:20px">{other}</ul>
 </div>
</section>
<section class="band map-band dark" aria-labelledby="map-h">
 <div class="wrap">
  <div class="head"><h2 id="map-h">Project map</h2><p>Every project on record with a known area. Choose a type, then tap a pin.</p></div>
  <div class="chips" id="chips" role="group" aria-label="Filter projects by type"></div>
  <div class="map-wrap">
   <div id="map" role="region" aria-label="Map of project locations"></div>
   <div class="places"><h3 id="places-title">All projects</h3><p class="sum" id="places-sum"></p><ul id="places-list"></ul></div>
  </div>
  <p class="map-note">Pins mark the town or suburb, not the exact site.</p>
  <div class="list-panel">
   <h3 id="list-title">All projects</h3>
   <table class="sched"><thead><tr><th scope="col">Project</th><th scope="col" class="t">Area</th><th scope="col">Completed</th></tr></thead><tbody id="list-body"></tbody></table>
   <button class="btn btn--line more-btn" id="more-btn" type="button" hidden>Show all projects</button>
  </div>
 </div>
</section>
{quote_band()}"""
    page("areas.html", "Areas We Cover | Construction & Maintenance Gauteng | Bismilla & Associates",
         "Bismilla & Associates works across Boksburg, Benoni, Germiston, Kempton Park, Brakpan, Springs, Alberton, Edenvale, Bedfordview, Johannesburg, Midrand, Centurion and Pretoria.",
         body, leaflet=True)


def about_page():
    body = banner("About", "About Bismilla & Associates", "A Boksburg practice with roots going back to 1965, led by a quantity surveyor who has priced and managed building work since 1995.", "photo-1503387762-592deb58ef4e", cta_pair("Hi Nawaaz, I'd like to talk about a project.")) + f"""<section class="band" aria-labelledby="who-h">
 <div class="wrap two-col">
  <div class="prose">
   <h2 id="who-h">Who we are</h2>
   <p>Bismilla &amp; Associates is based in Beyers Park, Boksburg. Our practice grew from a quantity surveying partnership founded in 1965, and has traded as Bismilla &amp; Associates since 2021 under Managing Director Nawaaz Bismilla.</p>
   <p>Since 2017 we have delivered full turnkey projects with a professional team of consultants and skilled artisans, and today we handle everything from minor repairs to complete turnkey projects: plumbing, electrical, waterproofing, maintenance, renovations, new builds, and quantity surveying and project management.</p>
   <h2>Registrations</h2>
   <div class="creds">
    <div><b>Registered Quantity Surveyor</b><span>SACQSP no. 2827 (Nawaaz Bismilla)</span></div>
    <div><b>BSc Quantity Surveying</b><span>University of the Witwatersrand</span></div>
    <div><b>ASAQS member</b><span>Member no. 3406</span></div>
    <div><b>B-BBEE</b><span>Level 1 contributor</span></div>
    <div><b>Company registration</b><span>1997/009628/23</span></div>
    <div><b>VAT number</b><span>433 0165 319</span></div>
   </div>
  </div>
  <ol class="timeline">
   <li><span class="yr">1965</span><p>Our practice is founded as a quantity surveying partnership.</p></li>
   <li><span class="yr">1994</span><p>Nawaaz Bismilla registers with the SACQSP as a quantity surveyor in training and joins the ASAQS.</p></li>
   <li><span class="yr">1995</span><p>He graduates from Wits with a BSc in Quantity Surveying and starts his career as a quantity surveyor.</p></li>
   <li><span class="yr">1997</span><p>Nawaaz becomes a partner in the practice.</p></li>
   <li><span class="yr">1998</span><p>He is registered with the SACQSP as a quantity surveyor, no. 2827.</p></li>
   <li><span class="yr">2017</span><p>We begin delivering full turnkey projects.</p></li>
   <li><span class="yr">2021</span><p>The practice becomes Bismilla &amp; Associates, led by Nawaaz Bismilla.</p></li>
  </ol>
 </div>
</section>
<section class="band band--soft" aria-labelledby="qual-h">
 <div class="wrap">
  <div class="head"><h2 id="qual-h">Qualifications</h2><p>Our principal’s degree, professional registration and membership. Tap a certificate to view it.</p></div>
  {cert_grid()}
 </div>
</section>
<section class="band" aria-labelledby="team-h">
 <div class="wrap">
  <div class="head head--center"><h2 id="team-h">Our team</h2><p>Qualified, experienced people on every project.</p></div>
  <div class="team">
   <div class="person person--lead"><div class="avatar" aria-hidden="true">NB</div><h3>Nawaaz Ahmed Bismilla</h3><p class="role">Managing Director and Principal</p><ul><li>BSc Quantity Surveying (Wits, 1995)</li><li>Registered Quantity Surveyor, SACQSP no. 2827</li><li>Member, ASAQS no. 3406</li><li>Quantity surveyor since 1995</li></ul></div>
   <div class="person"><div class="avatar" aria-hidden="true">SM</div><h3>Solomon Nhlanhla Magowa</h3><p class="role">Project Manager</p><ul><li>BTech Construction Management (TUT)</li><li>18 years’ experience</li></ul></div>
   <div class="person"><div class="avatar" aria-hidden="true">MP</div><h3>Mohammed Ismail Pandor</h3><p class="role">Document Control, Finance and Administration</p><ul><li>9 years’ experience</li></ul></div>
   <div class="person"><div class="avatar" aria-hidden="true">AB</div><h3>Aadil Bodiat</h3><p class="role">Technical Site Co-ordinator</p><ul><li>3 years’ experience</li></ul></div>
  </div>
 </div>
</section>
<section class="band band--soft" aria-labelledby="clients-h">
 <div class="wrap"><div class="head head--center"><h2 id="clients-h">Clients we have worked with</h2></div>
 <ul class="client-grid">{"".join(f"<li>{e(c)}</li>" for c in CLIENTS)}</ul></div>
</section>
{quote_band()}"""
    page("about.html", "About Us | Bismilla & Associates, Boksburg", "Bismilla & Associates, Boksburg: led by Nawaaz Bismilla, a quantity surveyor since 1995 and registered with the SACQSP. Level 1 B-BBEE contributor.", body)


def contact_page():
    body = banner("Contact and quote", "Contact us and get a quote", "Send us your requirements on WhatsApp with a few photos, call us, or complete the form. We will come back to you with a plan and a price.", "photo-1581006867287-9f90a3f3a8b0", cta_pair("Hi Nawaaz, I'd like a quote.")) + f"""<section class="band" aria-labelledby="c-h">
 <div class="wrap two-col">
  <div>
   <h2 id="c-h" style="font-size:32px">Get in touch</h2>
   <p style="margin-top:12px">Have drawings ready? <a href="upload-plans.html"><b>Submit your plans for pricing</b></a>.</p>
   <div class="creds" style="margin-top:24px">
    <div><b>Call or WhatsApp Nawaaz</b><span><a href="tel:{PHONE_INTL}">{PHONE}</a></span></div>
    <div><b>Email</b><span><a href="mailto:{EMAIL}">{EMAIL}</a></span></div>
    <div><b>Office</b><span>{ADDRESS}</span></div>
    <div><b>Office hours</b><span>Monday to Thursday 8:00 to 16:30<br>Friday 8:00 to 12:00</span></div>
   </div>
   <iframe class="map-embed" title="Map showing our office in Beyers Park, Boksburg" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=14+Manie+Maritz+Street,+Beyers+Park,+Boksburg&amp;output=embed"></iframe>
  </div>
  {quote_form()}
 </div>
</section>
"""
    page("contact.html", "Contact & Quote | Bismilla & Associates, Boksburg", "Get a quote from Bismilla & Associates: WhatsApp or call 082 321 3329, email info@kbqs.co.za, or visit 14 Manie Maritz Street, Beyers Park, Boksburg.", body, wa_text="Hi Nawaaz, I'd like a quote.")


def upload_page():
    body = banner("Submit your plans", "Submit your plans for pricing and construction", "Upload your architectural drawings and project brief. We review them, prepare a priced proposal, and can build the project for you from start to handover.", "photo-1581006867287-9f90a3f3a8b0", cta_pair("Hi Nawaaz, I'd like to submit my plans.")) + f"""<section class="band" aria-labelledby="up-h">
 <div class="wrap two-col">
  <div>
   <h2 id="up-h" style="font-size:32px">From drawings to a priced proposal</h2>
   <ol class="steps" style="margin-top:20px;padding-left:20px;display:grid;gap:14px;line-height:1.55">
    <li><b>Submit your documents.</b> Upload your plans and a short description of the project.</li>
    <li><b>Technical review.</b> Our quantity surveyor measures the drawings and reviews the scope of work.</li>
    <li><b>Priced proposal.</b> You receive a detailed, itemised price and a programme for the works.</li>
    <li><b>Construction.</b> If you appoint us, we deliver the project as a turnkey contract, from site establishment through to handover.</li>
   </ol>
   <p style="margin-top:20px">Accepted: PDF, DWG, DXF, images, Word, Excel and ZIP files, up to 5 MB in total. For larger drawing sets, email them to <a href="mailto:{PLANS_EMAIL}">{PLANS_EMAIL}</a> or send them on WhatsApp.</p>
   <p style="margin-top:12px">Your documents are treated as confidential and used only to prepare your proposal.</p>
  </div>
  <form class="form upload-form" action="https://formsubmit.co/{PLANS_EMAIL}" method="POST" enctype="multipart/form-data" data-email="{PLANS_EMAIL}" data-endpoint="https://formsubmit.co/ajax/{PLANS_EMAIL}">
   <h3>Submit your plans</h3>
   <div class="row"><div class="field"><label for="u-name">Full name</label><input id="u-name" name="name" type="text" autocomplete="name" required></div>
   <div class="field"><label for="u-phone">Phone number</label><input id="u-phone" name="phone" type="tel" autocomplete="tel" required></div></div>
   <div class="row"><div class="field"><label for="u-email">Email address</label><input id="u-email" name="email" type="email" autocomplete="email" required></div>
   <div class="field"><label for="u-site">Site address or suburb</label><input id="u-site" name="site_address" type="text" autocomplete="address-level2" required></div></div>
   <div class="field"><label for="u-type">Type of project</label><select id="u-type" name="project_type"><option>New building</option><option>Alterations and extensions</option><option>Shop fit-out</option><option>Commercial or industrial</option><option>Religious or educational</option><option>Quantity surveying only</option><option>Other</option></select></div>
   <div class="field"><label for="u-msg">Project description</label><textarea id="u-msg" name="message" rows="4" placeholder="Scope of work, target budget, preferred start date" required></textarea></div>
   <div class="field"><label for="u-files">Plans and documents</label><input id="u-files" name="attachment" type="file" multiple required accept=".pdf,.dwg,.dxf,.jpg,.jpeg,.png,.doc,.docx,.xls,.xlsx,.zip"></div>
   <input type="hidden" name="_subject" value="New plans submitted via kbqs.co.za">
   <input type="hidden" name="_template" value="table">
   <input type="hidden" name="_captcha" value="false">
   <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
   <label class="consent" style="display:flex;gap:10px;font-size:14px;align-items:flex-start"><input type="checkbox" required style="margin-top:4px"><span>I consent to Bismilla &amp; Associates using these details and documents to prepare a proposal and to contact me about it.</span></label>
   <button class="btn btn--purple" type="submit">Submit plans</button>
   <p class="note" role="status" aria-live="polite" id="u-status">Your documents are emailed securely to our office. We usually reply within one working day.</p>
  </form>
 </div>
</section>
"""
    page("upload-plans.html", "Submit Your Plans for Pricing | Bismilla & Associates", "Upload your building plans to Bismilla & Associates for a detailed priced proposal and turnkey construction. Quantity surveying and building in Boksburg and across Gauteng.", body, wa_text="Hi Nawaaz, I'd like to submit my plans.")


def extras():
    with open(os.path.join(ROOT, "assets", "data.js"), "w", encoding="utf-8") as f:
        f.write("window.BA_DATA=" + json.dumps({"towns": TOWNS, "cats": CATS, "projects": P}, ensure_ascii=False, separators=(",", ":")) + ";\n")
    pages = ["index.html"] + [s["slug"] + ".html" for s in SERVICES] + ["projects.html"] + [p["file"] for p in PROJECTS] + [ "areas.html", "about.html", "upload-plans.html", "contact.html"]
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                "".join(f"  <url><loc>{SITE}/{'' if p == 'index.html' else p}</loc></url>\n" for p in pages) + "</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    # Old kbqs.co.za addresses send visitors to the matching new page
    for old, new in {"about-us": "about.html", "services": "index.html", "clients": "projects.html", "projects": "projects.html",
                     "obligation": "about.html", "contact-us": "contact.html"}.items():
        os.makedirs(os.path.join(ROOT, old), exist_ok=True)
        with open(os.path.join(ROOT, old, "index.html"), "w") as f:
            f.write(f'<!doctype html><html lang="en-ZA"><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{SITE}/{new}"><meta http-equiv="refresh" content="0; url=../{new}"></head><body><p>This page has moved: <a href="../{new}">continue</a>.</p></body></html>\n')


if __name__ == "__main__":
    home()
    for s in SERVICES:
        service_page(s)
    projects_page(); areas_page(); about_page(); contact_page(); extras()
    if PLANS_EMAIL:
        upload_page()
    else:
        print("PLANS_EMAIL not set: upload-plans.html left as it is")
    print("built", 5 + len(SERVICES) + 1, "pages")
