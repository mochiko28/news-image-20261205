"""Build the newspaper SVG and rasterize it with librsvg."""

import argparse
import ctypes as ct
import json
import math
import re
import subprocess
from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from indexed_png import ISSUE_PALETTE, indexed_png
from scenes import illustration

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PAGE = 1024
LEFT = 12
RIGHT = PAGE - LEFT
GUTTER = 8
MAP_LEFT, MAP_TOP, MAP_WIDTH, MAP_HEIGHT = 674, 8, RIGHT - 674, 54
MAP_PIN_RADIUS = 13
# Offset crowded pins by story ID while keeping their geographic anchors.
MAP_PIN_CENTERS = {1: (866, 15), 3: (881, 47), 11: (779, 47), 10: (924, 16),
                   8: (895, 14), 9: (910, 47), 15: (852, 46)}
NUMBERS_TOP, NUMBER_WIDTH, NUMBER_HEIGHT, NUMBER_GAP = 107, 160, 44, 8
LEAD_TOP, LEAD_WIDTH, LEAD_HEIGHT, LEAD_SCENE = 157, 328, 246, 127
CARD_TOP, CARD_WIDTH, CARD_HEIGHT, CARD_SCENE, CARD_ROW_GAP = 406, 244, 178, 79, 5
BRIEF_TOP, BRIEF_HEADER, BRIEF_BAND = 768, 23, 18
BRIEF_SIZE, BRIEF_STEP, BRIEF_BAND_SIZE = 19, 20.75, 15
BRIEF_COLUMNS = (
    (262, ("europe",)),
    (248, ("middle-east-africa",)),
    (256, ("asia-pacific",)),
    (210, ("americas", "sport-tech-science")),
)
TIMELINE_TOP, FOOTER_TOP = 959, 993
HEADLINE_CLEARANCE, KICKER_HEIGHT = 4, 18
CAP_HEIGHT = .75
MIN_TYPE = 13
PAPER = "#faf5e8"
NAVY = "#18232d"
NEWS_INK = "#101419"
CARD = "#14181f"
WHITE = "#fff9ec"
MUTED = "#374151"
RULE = "#d8cbb7"
ACCENT = "#9b352f"
GOLD = "#ffd495"
PREVIEW = re.compile(r"\b(?:today|set\s+(?:for|to)|expected|scheduled|slated|to\s+hold)\b|\bwill(?=\s)",
                     re.IGNORECASE)
LEAD_KICKER = ("#29343e", GOLD)
CARD_KICKER = ("#eee3d1", NAVY)
REGION_GROUPS = {
    "Europe": "europe", "Africa": "middle-east-africa", "Middle East": "middle-east-africa",
    "Americas": "americas", "Asia": "asia-pacific", "Oceania": "asia-pacific", "Global": "sport-tech-science",
}
BRIEF_BANNERS = {
    "europe": ("EUROPE", LEAD_KICKER),
    "middle-east-africa": ("MIDDLE EAST & AFRICA", LEAD_KICKER),
    "asia-pacific": ("ASIA-PACIFIC", CARD_KICKER),
    "americas": ("AMERICAS", CARD_KICKER),
    "sport-tech-science": ("SPORT · TECH · SCIENCE", CARD_KICKER),
}
STATUSES = {
    "CONFIRMED": ("#d8e8cf", "#294732"),
    "OFFICIAL": ("#d7e8ef", "#25445a"),
    "REPORTED": ("#f7e1af", "#603a12"),
    "CLAIM": ("#f8dcd6", "#872e32"),
}

LEAD_COPY = {
    1: ("Russian barrage hits\nKaniv dam", "13 REGIONS DAMAGED"),
    2: ("Gambians vote\nby marble", "1,773 POLLING STATIONS"),
    3: ("Houthi missile hits\nFarasan port pier", "Riyadh missile downed"),
}
CARD_COPY = {
    4: ("Fort Hood gunman\nNidal Hasan executed", "FIRING SQUAD"),
    5: ("Fujian tunnel fire:\n26 deaths confirmed", "DRIVER DETAINED"),
    11: ("Guayaquil floods after\n12+ hours of rain", "DAM 83.9 OF 85 M"),
    7: ("Bitcoin hits $41,400,\nrebounds to ~$44,600", "DOWN ~25% THIS WEEK"),
    10: ("Reko Diq siege ends:\n8 hostages killed", "7 ATTACKERS KILLED"),
    8: ("MI6 chief warns of\n'catastrophic' AI risk", "600,000+ RUSSIAN DEAD"),
    9: ("Indian tanker Desh\nViraat hit off Fujairah", "33 CREW SAFE"),
    15: ("Families flee\nUvira fighting", "30,000+ INTO BURUNDI"),
}
CARD_FACTS = {
    4: "Supreme Court denied final stay",
    5: "Xinhua confirms Jikeng toll",
    11: "Daule River towns on alert",
    7: "Rebound reported at 17:56 UTC",
    10: "Barrick suspends operations",
    8: "Calls for testing of AI models",
    9: "Fire put out aboard tanker",
    15: "Burundi FM: crossed in 72 hours",
}
KICKER_OVERRIDES = {7: "GLOBAL · MARKETS", 15: "DR CONGO · REFUGEES"}
NUMBERS = (
    (1, "25/25", "Cruise missiles downed"),
    (9, "3", "UKMTO incidents off UAE"),
    (12, "4,000+", "In flooded Gaza camps"),
    (26, "3:52.23", "Marchand 400m IM WR"),
    (33, "71 votes", "Wairarapa recount lead"),
    (2, "1,146,474", "Registered in Gambia"),
)
BRIEF_COPY = {
    31: ("Power cuts", "in most of Ukraine"),
    36: ("Belgium", "calls budget talks"),
    54: ("Lavrov", "rules out Kyiv in NATO"),
    23: ("France", "halves RU tourist visas"),
    22: ("Rome", "health workers march"),
    53: ("German Greens", "re-elect duo"),
    52: ("Vannes", "water cannon used"),
    41: ("Hezbollah:", "protests to go on"),
    44: ("IRGC", "claims US boat seizure"),
    55: ("Nigeria", "Plateau attack toll up"),
    56: ("Eisenkot", "in coalition talks"),
    51: ("UN chief", "meets Iran’s FM"),
    57: ("Kenya", "warns on poll protests"),
    40: ("KwaZulu-Natal", "crash kills 6"),
    6: ("China", "water-cannons PH ship"),
    20: ("Odisha", "liquor toll: 37 reported"),
    19: ("SpiceJet", "halts regular flights"),
    32: ("Kadena", "drill defies Okinawa"),
    34: ("AAP", "wins ~45 Punjab wards"),
    43: ("East Pacific", "M6.1 quake"),
    13: ("Machado", "convoy pelted"),
    59: ("Bolivia", "strike talks fail"),
    14: ("Hadjar", "first F1 pole"),
    27: ("Sixers", "win WBBL final"),
    25: ("Chelsea", "3–0 Liverpool"),
    37: ("AI labs", "flag crypto flaws"),
}
TIMELINE_STORIES = (None, 5, 2, 7, None, None, 2, 4)
STORY_NUMBERS = {story_id: number for number, story_id in enumerate((*LEAD_COPY, *CARD_COPY), 1)}
SOURCES = "Sources include Reuters, AP, AFP, Al Jazeera, Xinhua, Ukrinform, SPA, Philstar, CoinDesk, RFI and El Universo"


class TextMetrics(NamedTuple):
    advance: float
    top: float
    bottom: float
    left: float
    right: float


def text_measurer():
    """Use the same Pango font metrics as the SVG rasterizer."""
    pango = ct.CDLL("libpango-1.0.so.0")
    pangocairo = ct.CDLL("libpangocairo-1.0.so.0")
    cairo = ct.CDLL("libcairo.so.2")
    gobject = ct.CDLL("libgobject-2.0.so.0")

    def bind(library, name, result, *arguments):
        function = getattr(library, name)
        function.restype = result
        function.argtypes = arguments
        return function

    pointer = ct.c_void_p
    font_map = bind(pangocairo, "pango_cairo_font_map_get_default", pointer)()
    context = bind(pango, "pango_font_map_create_context", pointer, pointer)(font_map)
    options = bind(cairo, "cairo_font_options_create", pointer)()
    bind(cairo, "cairo_font_options_set_hint_style", None, pointer, ct.c_int)(options, 1)  # CAIRO_HINT_STYLE_NONE
    bind(cairo, "cairo_font_options_set_hint_metrics", None, pointer, ct.c_int)(options, 1)  # CAIRO_HINT_METRICS_OFF
    bind(pangocairo, "pango_cairo_context_set_font_options", None, pointer, pointer)(context, options)
    bind(cairo, "cairo_font_options_destroy", None, pointer)(options)
    bind(pango, "pango_context_set_round_glyph_positions", None, pointer, ct.c_int)(context, 0)
    layout = bind(pango, "pango_layout_new", pointer, pointer)(context)
    bind(gobject, "g_object_unref", None, pointer)(context)
    describe = bind(pango, "pango_font_description_from_string", pointer, ct.c_char_p)
    set_font = bind(pango, "pango_layout_set_font_description", None, pointer, pointer)
    free = bind(pango, "pango_font_description_free", None, pointer)
    set_text = bind(pango, "pango_layout_set_text", None, pointer, ct.c_char_p, ct.c_int)
    class Rectangle(ct.Structure):
        _fields_ = [(field, ct.c_int) for field in ("x", "y", "width", "height")]

    rectangle_pointer = ct.POINTER(Rectangle)
    get_extents = bind(pango, "pango_layout_get_extents", None, pointer, rectangle_pointer, rectangle_pointer)
    get_baseline = bind(pango, "pango_layout_get_baseline", ct.c_int, pointer)

    @lru_cache(maxsize=2048)
    def measure(value, size, bold=False, serif=False):
        family = "FreeSerif" if serif else "FreeSans"
        style = " Bold" if bold else ""
        font = describe(f"{family}{style} {size}px".encode())
        set_font(layout, font)
        free(font)
        set_text(layout, value.encode(), -1)
        ink, logical = Rectangle(), Rectangle()
        get_extents(layout, ct.byref(ink), ct.byref(logical))
        ink_top = (ink.y - get_baseline(layout)) / 1024
        return TextMetrics(logical.width / 1024, min(ink_top, -CAP_HEIGHT * size),
                           ink_top + ink.height / 1024, ink.x / 1024, (ink.x + ink.width) / 1024)

    return measure


text_metrics = text_measurer()


def width(value, size, bold=False, serif=False):
    return text_metrics(value, size, bold, serif).advance


def wrap(value, size, box, bold=False, serif=False):
    rows = []
    for paragraph in value.splitlines():
        current = ""
        for word in paragraph.split():
            if width(word, size, bold, serif) > box:
                raise ValueError(f"Word too wide for {box}px at {size}px: {word!r}")
            candidate = f"{current} {word}".strip()
            if current and width(candidate, size, bold, serif) > box:
                rows.append(current)
                current = word
            else:
                current = candidate
        if current:
            rows.append(current)
    return rows


def text(x, y, value, *, size, box, lines=1, step=None, bold=False, serif=False,
         fill=NAVY, element_id=None, anchor="start"):
    """Wrap at word boundaries and reject text outside its allotted space."""
    if size < MIN_TYPE:
        raise ValueError(f"Type below {MIN_TYPE}px: {value!r}")
    rows = wrap(value, size, box, bold, serif)
    if len(rows) > lines:
        raise ValueError(f"Text needs {len(rows)} lines, limit {lines}, width {box}px: {value!r}")
    element = f' id="{element_id}"' if element_id else ""
    family = ' font-family="FreeSerif"' if serif else ""
    weight = "bold" if bold else "normal"
    step = step if step is not None else size * 1.06
    spans = "".join(f'<tspan x="{x}" y="{y + i * step:.2f}">{escape(row)}</tspan>'
                    for i, row in enumerate(rows))
    return (f'<text{element}{family} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{spans}</text>')


def rect(x, y, w, h, fill, radius=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>'


def line(x1, y1, x2, y2, color=RULE, thickness=2):
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{thickness}"/>'


def chip(value, x, y, w, h, size, fill, ink, *, element_id):
    return "".join([
        f'<g id="{element_id}">', rect(x, y, w, h, fill, 2),
        text(x + w / 2, y + (h + size * .72) / 2, value, size=size, box=w - 6,
             bold=True, fill=ink, anchor="middle"),
        "</g>",
    ])


def marker(number, cx, cy, radius, size, fill, ink, *, element_id=None):
    return "".join([
        f'<g id="{element_id}">' if element_id else '<g class="timeline-number">',
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{fill}"/>',
        text(cx, cy + size * .35, str(number), size=size, box=radius * 2, bold=True,
             fill=ink, anchor="middle"),
        "</g>",
    ])


def story_kicker(story):
    return KICKER_OVERRIDES.get(story["id"], f'{story["place"]} · {story["field"]}'.upper())


def project(lon, lat):
    return (round(MAP_LEFT + MAP_WIDTH * (lon + 180) / 360, 1),
            round(MAP_TOP + MAP_HEIGHT * (90 - lat) / 180, 1))


def land_path(geojson):
    """Simplify Natural Earth rings in the masthead's pixel coordinates."""
    paths = []
    for feature in geojson["features"]:
        geometry = feature["geometry"]
        if geometry["type"] == "Polygon":
            polygons = [geometry["coordinates"]]
        elif geometry["type"] == "MultiPolygon":
            polygons = geometry["coordinates"]
        else:
            raise ValueError(f"Unsupported land geometry: {geometry['type']}")
        for polygon in polygons:
            for ring in polygon:
                points = []
                for lon, lat, *_ in ring[:-1]:
                    point = project(lon, lat)
                    if not points or math.dist(points[-1], point) >= 1:
                        points.append(point)
                if len(points) >= 3:
                    paths.append("M" + " ".join(f"{x:g},{y:g}" for x, y in points) + "Z")
    return "\n".join(paths)


def masthead_map(stories, land):
    parts = [
        '<g id="masthead-map">',
        f'<path d="{land}" fill="#8ea6b5" fill-rule="evenodd" '
        'stroke="#a8bcc1" stroke-width="1" stroke-linejoin="round"/>',
    ]
    pins = []
    for story_id, number in STORY_NUMBERS.items():
        story = stories[story_id]
        if story["region"] == "Global":
            continue
        ax, ay = project(story["lon"], story["lat"])
        x, y = MAP_PIN_CENTERS.get(story_id, (ax, ay))
        if math.dist((ax, ay), (x, y)) > MAP_PIN_RADIUS:
            parts.extend([line(ax, ay, x, y, NAVY, 3), line(ax, ay, x, y, GOLD, 1.25),
                          f'<circle cx="{ax}" cy="{ay}" r="1.75" fill="{GOLD}" stroke="{NAVY}"/>'])
        pins.append(marker(number, x, y, MAP_PIN_RADIUS, 20, ACCENT, WHITE, element_id=f"map-pin-{number}"))
    return "".join([*parts, *pins, "</g>"])


def numbers_panel(counts):
    counts_size = 18
    counts_left = RIGHT - width(counts, counts_size, bold=True)
    parts = [
        '<g id="saturday-numbers">',
        text(LEFT, NUMBERS_TOP - 6, "SATURDAY IN NUMBERS", size=15, box=195, bold=True, fill=ACCENT,
             element_id="numbers-heading"),
        line(LEFT + 184, NUMBERS_TOP - 11, round(counts_left - 8, 1), NUMBERS_TOP - 11, RULE, 1),
        text(RIGHT, NUMBERS_TOP - 6, counts, size=counts_size, box=345, bold=True, fill=NAVY,
             anchor="end", element_id="masthead-counts"),
    ]
    for index, (_, value, caption) in enumerate(NUMBERS):
        x = LEFT + index * (NUMBER_WIDTH + NUMBER_GAP)
        caption_width = NUMBER_WIDTH - 12
        caption_size = 14 if width(caption, 14) <= caption_width else MIN_TYPE
        parts.extend([
            f'<g id="number-tile-{index + 1}">', rect(x, NUMBERS_TOP, NUMBER_WIDTH, NUMBER_HEIGHT, "#eee3d1"),
            rect(x, NUMBERS_TOP, 2, NUMBER_HEIGHT, ACCENT),
            text(x + 8, NUMBERS_TOP + 22, value, size=26, box=NUMBER_WIDTH - 16, bold=True),
            text(x + 8, NUMBERS_TOP + 40, caption, size=caption_size, box=caption_width),
            '</g>',
        ])
    parts.append('</g>')
    return ''.join(parts)


def story_panel(story, x, y, w, h):
    story_id = story["id"]
    display_number = STORY_NUMBERS[story_id]
    lead = story_id in LEAD_COPY
    scene_h = LEAD_SCENE if lead else CARD_SCENE
    bottom = y + scene_h
    if lead:
        headline, badge = LEAD_COPY[story_id]
        fact = story["why_it_matters"]
        badge_size, badge_h = 18, 25
        headline_size, headline_step = 30, 31
    else:
        headline, badge = CARD_COPY[story_id]
        fact = CARD_FACTS[story_id]
        badge_size, badge_h = 15, 20
        headline_size, headline_step = 22, 23.25
    status = story["status"]
    chip_size = 14 if lead else 13
    status_w = math.ceil(width(status, chip_size, True)) + 12
    status_h = 20 if lead else 14
    status_y = y + h - status_h - 3 if lead else y + h - status_h - 1
    badge_y = bottom - KICKER_HEIGHT - badge_h - 2 if lead and story_id != 1 else y + 6
    badge_w = math.ceil(width(badge, badge_size, True)) + 14
    box = w - 20
    # Set the first baseline from the ink top so every headline clears the artwork.
    lines = headline.splitlines()
    first = lines[0]
    kicker_top = bottom - KICKER_HEIGHT if lead else bottom
    kicker_fill, kicker_ink = LEAD_KICKER if lead else CARD_KICKER
    headline_top = kicker_top + KICKER_HEIGHT + HEADLINE_CLEARANCE + .3
    baseline = headline_top - text_metrics(first, headline_size, True, True).top
    parts = [
        f'<g id="story-{story_id}">', rect(x, y, w, h, CARD if lead else WHITE),
        illustration(story["scene"], x, y, w, scene_h, story_id),
        chip(badge, x + w - badge_w - 6, badge_y, badge_w, badge_h,
             badge_size, NAVY, WHITE,
             element_id=f"badge-{story_id}"),
        chip(status, x + w - status_w - 8, status_y, status_w, status_h, chip_size, *STATUSES[status],
             element_id=f"status-{story_id}"),
        f'<g id="kicker-{story_id}">',
        rect(x, kicker_top, w, KICKER_HEIGHT, kicker_fill),
        text(x + (10 if lead else 30), kicker_top + 14, story_kicker(story), size=15,
             box=box if lead else w - 38, bold=True, fill=kicker_ink),
        '</g>',
        (marker(display_number, x + 21, y + 21, 15, 18, PAPER, NAVY, element_id=f"card-number-{display_number}")
         if lead else marker(display_number, x + 16, kicker_top + 9, 8.5, 13, NAVY, WHITE,
                             element_id=f"card-number-{display_number}")),
        text(x + 10, baseline, headline, size=headline_size, box=box, lines=2, step=headline_step,
             bold=True, serif=True, fill=WHITE if lead else NAVY, element_id=f"headline-{story_id}"),
    ]
    if lead:
        parts.extend([
            text(x + 10, bottom + 79, fact, size=17, box=box, lines=2, step=18.5,
                 fill=WHITE, element_id=f"fact-{story_id}"),
            text(x + 10, y + h - 5, story["source"], size=14, box=box - status_w - 8,
                 fill="#d8dedf", element_id=f"source-{story_id}"),
        ])
    else:
        fact_y = baseline + (len(lines) - 1) * headline_step + 17.9
        parts.extend([
            text(x + 10, fact_y, fact, size=14 if story_id == 8 else 15,
                 box=box, fill=NAVY, element_id=f"fact-{story_id}"),
            text(x + 10, y + h - 4, story["source"], size=13, box=box - status_w - 4,
                 fill=MUTED, element_id=f"source-{story_id}"),
        ])
    parts.append("</g>")
    return "".join(parts)


def brief_group(story):
    if story["field"] in {"Sport", "Tech"}:
        return "sport-tech-science"
    return REGION_GROUPS[story["region"]]


def brief_columns(stories):
    groups = {group: [] for group in BRIEF_BANNERS}
    for number in BRIEF_COPY:
        groups[brief_group(stories[number])].append(number)
    x = LEFT
    for column_width, column_groups in BRIEF_COLUMNS:
        band_top = BRIEF_TOP + BRIEF_HEADER + 1
        layout = []
        for group in column_groups:
            baseline = band_top + BRIEF_BAND + 17
            items = [(number, baseline + row * BRIEF_STEP) for row, number in enumerate(groups[group])]
            layout.append((group, band_top, items))
            band_top = items[-1][1] + 7
        yield x, column_width, layout
        x += column_width + GUTTER


def brief_panel(stories):
    parts = [
        '<g id="briefs">', rect(LEFT, BRIEF_TOP, RIGHT - LEFT, BRIEF_HEADER, NAVY),
        text(LEFT + 8, BRIEF_TOP + 17, "ALSO ON SATURDAY 5 DECEMBER", size=17, box=450, bold=True, fill=WHITE),
    ]
    for column, (x, column_width, groups) in enumerate(brief_columns(stories)):
        parts.append(f'<g id="brief-column-{column + 1}">')
        for group, band_top, items in groups:
            title, (fill, ink) = BRIEF_BANNERS[group]
            parts.extend([
                f'<g id="brief-group-{group}">',
                chip(title, x, band_top, column_width, BRIEF_BAND, BRIEF_BAND_SIZE, fill, ink,
                     element_id=f"brief-region-{group}"),
            ])
            for number, y in items:
                lead, rest = BRIEF_COPY[number]
                start = x + 2
                rest_x = start + width(lead + "\u00a0", BRIEF_SIZE, True)
                assert rest_x + width(rest, BRIEF_SIZE) <= x + column_width - 2, f"Brief {number} is too wide"
                parts.append(
                    f'<g id="brief-{number}"><text id="headline-{number}" font-size="{BRIEF_SIZE}" fill="{NEWS_INK}">'
                    f'<tspan x="{start}" y="{y}" font-weight="bold">{escape(lead)}</tspan>'
                    f'<tspan x="{rest_x:.3f}" y="{y}">{escape(rest)}</tspan></text></g>'
                )
            parts.append("</g>")
        parts.append("</g>")
    parts.append("</g>")
    return "".join(parts)


def timeline_panel(timeline):
    parts = ['<g id="timeline">', rect(LEFT, TIMELINE_TOP, RIGHT - LEFT, FOOTER_TOP - TIMELINE_TOP, "#eee3d1"),
             text(LEFT + 8, TIMELINE_TOP + 13, "THE DAY\nIN UTC", size=15, box=82, lines=2, bold=True, fill=ACCENT)]
    for index, (item, story_id) in enumerate(zip(timeline, TIMELINE_STORIES, strict=True)):
        row, col = divmod(index, 4)
        x = LEFT + 95 + 225 * col
        y = TIMELINE_TOP + 12.2 + row * 17.4
        parts.append(f'<g id="timeline-{index + 1}">')
        if story_id is not None:
            parts.append(marker(STORY_NUMBERS[story_id], x + 9, y - 5, 8.5, 15, NAVY, WHITE))
        offset = 21 if story_id is not None else 0
        parts.extend([
            text(x + offset, y, item["utc"], size=15, box=41, bold=True, fill=ACCENT),
            text(x + offset + 44, y, item["label"], size=15, box=176 - offset, fill=NEWS_INK),
            "</g>",
        ])
    parts.append("</g>")
    return "".join(parts)


def footer_panel(data):
    return "".join([
        '<g id="footer">', line(LEFT, FOOTER_TOP, RIGHT, FOOTER_TOP, ACCENT, 1),
        text(LEFT, 1005.15, data["date_check"], size=15, box=RIGHT - LEFT, fill=NEWS_INK, element_id="date-check"),
        text(LEFT, 1021, SOURCES, size=14, box=RIGHT - LEFT, fill=MUTED, element_id="sources"),
        "</g>",
    ])


def lint_copy(data):
    fields = [(f'story {story["id"]} {field}', story[field])
              for story in data["stories"] for field in ("headline", "fact", "why_it_matters") if field in story]
    fields.extend(("masthead deck", value) for value in data["deck"])
    fields.extend(("timeline", item["label"]) for item in data["timeline"])
    hits = [f"{label}: {match[0]!r}" for label, value in fields for match in PREVIEW.finditer(value)]
    if hits:
        raise ValueError("Preview wording: " + ", ".join(hits))


def render(data, land):
    lint_copy(data)
    stories = {story["id"]: story for story in data["stories"]}
    tile_ids = {story_id for story_id, _, _ in NUMBERS}
    if (len(stories) != len(data["stories"])
            or set(stories) != LEAD_COPY.keys() | CARD_COPY.keys() | BRIEF_COPY.keys() | tile_ids):
        raise ValueError("Layout copy must cover every story.")
    counts = f'{len(stories)} STORIES · {len({story["region"] for story in stories.values()})} REGIONS · TIMES UTC'
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        rect(0, 0, PAGE, PAGE, PAPER),
        '<g id="masthead">', rect(0, 0, PAGE, 84, NAVY), rect(0, 84, PAGE, 2, ACCENT),
        text(LEFT, 49, data["date"], size=57, box=675, bold=True, serif=True, fill=WHITE, element_id="masthead-date"),
        masthead_map(stories, land),
        text(LEFT, 77, " · ".join(data["deck"]), size=18, box=RIGHT - LEFT, bold=True, fill=WHITE,
             element_id="masthead-deck"),
        "</g>",
        numbers_panel(counts),
    ]
    for i, number in enumerate(LEAD_COPY):
        parts.append(story_panel(stories[number], LEFT + (LEAD_WIDTH + GUTTER) * i, LEAD_TOP,
                                 LEAD_WIDTH, LEAD_HEIGHT))
    for i, number in enumerate(CARD_COPY):
        row, col = divmod(i, 4)
        parts.append(story_panel(stories[number], LEFT + (CARD_WIDTH + GUTTER) * col,
                                 CARD_TOP + (CARD_HEIGHT + CARD_ROW_GAP) * row, CARD_WIDTH, CARD_HEIGHT))
    parts.extend([brief_panel(stories), timeline_panel(data["timeline"]), footer_panel(data), "</svg>"])
    return "\n".join(parts) + "\n"


def preview_png(png, destination, size):
    """Scale the finished entry as seen by the judge."""
    encoded = b64encode(png.read_bytes()).decode("ascii")
    wrapper = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{PAGE}" height="{PAGE}"><image width="{PAGE}" height="{PAGE}" '
               f'xlink:href="data:image/png;base64,{encoded}"/></svg>')
    subprocess.run(["rsvg-convert", "-w", str(size), "-o", str(destination)], input=wrapper.encode(), check=True)


def build(land_file=None):
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    land = (land_path(json.loads(land_file.read_text(encoding="utf-8"))) if land_file is not None
            else (HERE / "masthead_land.path").read_text(encoding="utf-8").strip())
    page = render(data, land)
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as directory:
        stage = Path(directory)
        svg = stage / "page.svg"
        svg.write_text(page, encoding="utf-8")
        png = stage / "entry.png"
        subprocess.run(["rsvg-convert", "-o", str(png), str(svg)], check=True)
        png.write_bytes(indexed_png(png.read_bytes(), ISSUE_PALETTE))
        if png.stat().st_size > 1_048_576:
            raise ValueError(f"Rendered PNG exceeds 1 MiB: {png.stat().st_size} bytes.")
        for size in (300, 512):
            preview_png(png, stage / f"preview{size}.png", size)
        png.replace(HERE.parent / png.name)
        for path in stage.iterdir():
            path.replace(OUT / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", type=Path, help="Natural Earth land GeoJSON for the masthead map")
    build(parser.parse_args().land)
