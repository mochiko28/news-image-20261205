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

from scenes import illustration

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PAGE = 1024
LEFT = 12
RIGHT = PAGE - LEFT
GUTTER = 8
NUMBERS_TOP, NUMBER_WIDTH, NUMBER_HEIGHT, NUMBER_GAP = 107, 160, 44, 8
LEAD_TOP, LEAD_WIDTH, LEAD_HEIGHT, LEAD_SCENE = 157, 328, 231, 125
CARD_TOP, CARD_WIDTH, CARD_HEIGHT, CARD_SCENE, CARD_ROW_GAP = 394, 244, 140, 74, 6
BRIEF_TOP, BRIEF_STEP, BRIEF_COLUMNS = 686, 19, 3
TIMELINE_TOP, FOOTER_TOP = 920, 969
HEADLINE_CLEARANCE, KICKER_HEIGHT = 4, 18
CAP_HEIGHT = .75
MIN_TYPE = 13
PAPER = "#faf5e8"
NAVY = "#18232d"
CARD = "#14181f"
WHITE = "#fff9ec"
MUTED = "#536068"
RULE = "#d8cbb7"
ACCENT = "#9b352f"
GOLD = "#ffd495"
PREVIEW = re.compile(r"\b(?:today|set\s+(?:for|to)|expected|scheduled|slated|to\s+hold)\b|\bwill(?=\s)",
                     re.IGNORECASE)
REGION_TAGS = dict(zip(("Europe", "Africa", "Middle East", "Americas", "Asia", "Oceania", "Global"),
                       ("EUR", "AFR", "MEA", "AMR", "ASI", "OCE", "GLB")))
REGION_COLORS = dict(zip(REGION_TAGS, ("#3b546f", "#6a4d27", "#883f47", "#32635f", "#69466f", "#405c40", "#514d42")))
STATUSES = {
    "CONFIRMED": ("#d8e8cf", "#294732"),
    "OFFICIAL": ("#d7e8ef", "#25445a"),
    "REPORTED": ("#f7e1af", "#603a12"),
    "CLAIM": ("#f8dcd6", "#872e32"),
}

LEAD_COPY = {
    1: ("Russian barrage hits\nKyiv and Kaniv dam", "Kaniv dam road was closed", "12 dead across Ukraine"),
    2: ("Gambians vote\nby marble", "Polls closed around 17:00 UTC", "Count under way"),
    3: ("Houthi missiles target\nRiyadh and Farasan", "Farasan pier hit, 0 injuries", "1 missile downed"),
}
CARD_COPY = {
    4: ("Fort Hood gunman\nexecuted", "First since 1961"),
    5: ("Fujian tunnel fire\nkills 26", "26 dead"),
    6: ("China water-cannons\nPhilippine ship", "Water cannon"),
    7: ("Bitcoin falls\nto $41,400", "$41,400"),
    10: ("Reko Diq\nsiege ended", "950+ rescued"),
    11: ("Guayaquil floods", "12+ hours of rain"),
    12: ("Floods hit 12\nGaza camps", "12 camps"),
    15: ("30,000+ flee\nUvira fighting", "30,000+ fled"),
}
CARD_FACTS = {
    4: "US military’s first since 1961",
    5: "Truck fire in Jikeng tunnel",
    6: "Targeted BRP Teresa Magbanua",
    7: "Lowest since early 2024",
    10: "BLF claims Barrick mine attack",
    11: "Daule-Peripa dam near full",
    12: "Officials count 4,000+ people",
    15: "30,000+ to Burundi in 3 days",
}
KICKER_OVERRIDES = {6: "PHILIPPINES · MARITIME", 7: "GLOBAL · MARKETS"}
NUMBERS = (
    (1, "123", "Drones · Ukraine"),
    (1, "12", "Dead across Ukraine"),
    (2, "1,146,474", "Registered in Gambia"),
    (5, "26", "Dead in Fujian fire"),
    (8, "600,000+", "Russian dead · MI6 est."),
    (7, "$41,400", "Bitcoin low · 13:05 UTC"),
)
BRIEF_COPY = {
    8: ("MI6", "est. 600,000+ Russian troops dead"),
    9: ("Desh Viraat", "hit by projectile"),
    13: ("Machado’s convoy", "pelted"),
    14: ("Hadjar", "takes first F1 pole"),
    16: ("Zaporizhzhia", "Christmas tree: 5 hurt"),
    17: ("Mangione", "filing seeks 25-year cap"),
    19: ("SpiceJet", "suspends flights 5–10 Dec"),
    20: ("Odisha", "toxic liquor toll hits 34"),
    21: ("Plateau attacks", "54–62 dead, reports say"),
    22: ("Rome health march", "60+ groups back it"),
    23: ("France", "halves Russian tourist visas"),
    24: ("Meloni", "speaks at Atreju"),
    25: ("Chelsea", "3–0 Liverpool"),
    26: ("Marchand", "400m IM WR: 3:52.23"),
    27: ("Sydney Sixers", "win WBBL"),
    28: ("Man U 3–1 Coventry", "95-min protest delay"),
    29: ("Villarreal", "3–1 Real Sociedad"),
    30: ("Inter 4–4 at Frosinone", "from 4–1 down"),
    31: ("Ukraine", "faces 24-hour power cuts"),
    32: ("US defies Okinawa", "8th Kadena jump drill"),
    33: ("Labour", "holds Wairarapa by 71 (recount)"),
    34: ("AAP", "wins ~45 of 52 Punjab civic wards"),
    35: ("Carney", "1st Canadian Charlemagne winner"),
    36: ("De Wever", "recalls coalition for €10bn talks"),
    37: ("Anthropic/OpenAI", "AI found crypto flaws"),
    38: ("London", "stages anti-AI Machines march"),
    39: ("Kenya minister", "warns rivals re Jan demos"),
    40: ("KwaZulu-Natal", "head-on crash kills 6"),
    41: ("Qassem", "vows protests in Beirut"),
    42: ("Greens re-elect", "Brantner, Banaszak"),
    43: ("E Pacific Rise", "M6.1 quake, no tsunami"),
    44: ("IRGC claims", "US drone boat seizure"),
}
TIMELINE_STORIES = (None, 3, 5, 2, 7, None, 2, 4)
STORY_NUMBERS = {story_id: number for number, story_id in enumerate((*LEAD_COPY, *CARD_COPY), 1)}
SOURCES = "Sources: Reuters, AP, AFP, Al Jazeera, Xinhua, Ukrinform, SPA, Philstar, CoinDesk, RFI, El Universo and others"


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


def numbers_panel():
    parts = [
        '<g id="saturday-numbers">',
        text(LEFT, NUMBERS_TOP - 6, "SATURDAY IN NUMBERS", size=15, box=195, bold=True, fill=ACCENT,
             element_id="numbers-heading"),
        line(LEFT + 184, NUMBERS_TOP - 11, RIGHT, NUMBERS_TOP - 11, RULE, 1),
    ]
    for index, (_, value, caption) in enumerate(NUMBERS):
        x = LEFT + index * (NUMBER_WIDTH + NUMBER_GAP)
        parts.extend([
            f'<g id="number-tile-{index + 1}">', rect(x, NUMBERS_TOP, NUMBER_WIDTH, NUMBER_HEIGHT, "#eee3d1"),
            rect(x, NUMBERS_TOP, 2, NUMBER_HEIGHT, ACCENT),
            text(x + 8, NUMBERS_TOP + 22, value, size=26, box=NUMBER_WIDTH - 16, bold=True),
            text(x + 8, NUMBERS_TOP + 40, caption, size=14, box=NUMBER_WIDTH - 16),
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
        headline, fact, badge = LEAD_COPY[story_id]
        badge_size, badge_h = 18, 25
        headline_size, headline_step = 30, 31
    else:
        headline, badge = CARD_COPY[story_id]
        fact = CARD_FACTS[story_id]
        badge_size, badge_h = 17, 22
        headline_size, headline_step = 22, 23.25
    status = story["status"]
    chip_size = 14 if lead else 13
    status_w = math.ceil(width(status, chip_size, True)) + 12
    status_y = y + h - 23 if lead else y + 6
    badge_w = math.ceil(width(badge, badge_size, True)) + 14
    box = w - 20
    # Set the first baseline from the ink top so every headline clears the artwork.
    lines = headline.splitlines()
    first = lines[0]
    baseline = bottom + HEADLINE_CLEARANCE + .3 - text_metrics(first, headline_size, True, True).top
    parts = [
        f'<g id="story-{story_id}">', rect(x, y, w, h, CARD),
        illustration(story["scene"], x, y, w, scene_h, story_id),
        marker(display_number, x + 21, y + 21, 15, 18, PAPER, NAVY, element_id=f"card-number-{display_number}"),
        chip(badge, x + w - badge_w - 6, bottom - KICKER_HEIGHT - badge_h - 2, badge_w, badge_h,
             badge_size, NAVY, WHITE,
             element_id=f"badge-{story_id}"),
        chip(status, x + w - status_w - 8, status_y, status_w, 20, chip_size, *STATUSES[status],
             element_id=f"status-{story_id}"),
        f'<g id="kicker-{story_id}">', rect(x, bottom - KICKER_HEIGHT, w, KICKER_HEIGHT, "#29343e"),
        text(x + 10, bottom - 4, story_kicker(story), size=15, box=box, bold=True, fill=GOLD),
        '</g>',
        text(x + 10, baseline, headline, size=headline_size, box=box, lines=2, step=headline_step,
             bold=True, serif=True, fill=WHITE, element_id=f"headline-{story_id}"),
    ]
    if lead:
        parts.extend([
            text(x + 10, bottom + 79, fact, size=17, box=box, fill=WHITE, element_id=f"fact-{story_id}"),
            text(x + 10, y + h - 8, story["source"], size=14, box=box - status_w - 8,
                 fill="#d8dedf", element_id=f"source-{story_id}"),
        ])
    else:
        fact_y = baseline + (len(lines) - 1) * headline_step + 18.5
        parts.append(text(x + 10, fact_y, fact, size=15, box=box,
                          fill="#d8dedf", element_id=f"fact-{story_id}"))
    parts.append("</g>")
    return "".join(parts)


def brief_panel(briefs):
    parts = [
        '<g id="briefs">', rect(LEFT, BRIEF_TOP, RIGHT - LEFT, 23, NAVY),
        text(LEFT + 8, BRIEF_TOP + 17, "ALSO ON SATURDAY 5 DECEMBER", size=17, box=450, bold=True, fill=WHITE),
    ]
    rows = math.ceil(len(briefs) / BRIEF_COLUMNS)
    for column in range(BRIEF_COLUMNS):
        x = LEFT + column * (LEAD_WIDTH + GUTTER)
        parts.append(f'<g id="brief-column-{column + 1}">')
        for row, story in enumerate(briefs[column * rows:(column + 1) * rows]):
            y = BRIEF_TOP + 25 + row * BRIEF_STEP
            number, region = story["id"], story["region"]
            lead, rest = BRIEF_COPY[number]
            size = 15
            start = x + 40
            advance = width(lead + "\u00a0", size, True)
            assert advance + width(rest, size) <= LEAD_WIDTH - 42, f"Brief {number} is too wide"
            parts.extend([
                f'<g id="brief-{number}">',
                chip(REGION_TAGS[region], x, y, 36, 17, 13, REGION_COLORS[region], WHITE,
                     element_id=f"brief-region-{number}"),
                f'<text id="headline-{number}" font-size="{size}" fill="{NAVY}">'
                f'<tspan x="{start}" y="{y + 13}" font-weight="bold">{escape(lead)}</tspan>'
                f'<tspan x="{start + advance:.3f}" y="{y + 13}">{escape(rest)}</tspan></text>',
                "</g>",
            ])
        parts.append("</g>")
    parts.append("</g>")
    return "".join(parts)


def timeline_panel(timeline):
    parts = ['<g id="timeline">', rect(LEFT, TIMELINE_TOP, RIGHT - LEFT, 49, "#eee3d1"),
             text(LEFT + 8, TIMELINE_TOP + 14, "THE DAY IN UTC", size=15, box=150, bold=True, fill=ACCENT)]
    for index, (item, story_id) in enumerate(zip(timeline, TIMELINE_STORIES, strict=True)):
        row, col = divmod(index, 4)
        x = LEFT + 8 + 250 * col
        y = TIMELINE_TOP + 28 + row * 17
        parts.append(f'<g id="timeline-{index + 1}">')
        if story_id is not None:
            parts.append(marker(STORY_NUMBERS[story_id], x + 9, y - 5, 8.5, 15, NAVY, WHITE))
        parts.extend([
            text(x + 21, y, item["utc"], size=15, box=41, bold=True, fill=ACCENT),
            text(x + 67, y, item["label"], size=15, box=171),
            "</g>",
        ])
    parts.append("</g>")
    return "".join(parts)


def footer_panel(data):
    excluded = " · ".join(f'{item["text"]} ({item["true_date"]})' for item in data["excluded"])
    copy = f"Happened or first reported Sat 5 Dec (any time zone). Excluded: {excluded}"
    return "".join([
        '<g id="footer">', line(LEFT, FOOTER_TOP, RIGHT, FOOTER_TOP, ACCENT),
        text(LEFT, 982, data["outcomes"], size=14, box=RIGHT - LEFT, bold=True, element_id="outcomes"),
        text(LEFT, 997, "5 DECEMBER CHECK", size=13, box=149, bold=True, fill=ACCENT,
             element_id="date-check-heading"),
        text(LEFT + 154, 997, copy, size=13, box=RIGHT - LEFT - 154, element_id="date-check"),
        text(LEFT, 1012, SOURCES, size=13, box=RIGHT - LEFT, fill=MUTED, element_id="sources"),
        "</g>",
    ])


def lint_copy(data):
    fields = [(f'story {story["id"]} {field}', story[field])
              for story in data["stories"] for field in ("headline", "fact", "why_it_matters") if field in story]
    fields.extend(("masthead deck", value) for value in data["deck"])
    fields.extend(("timeline", item["label"]) for item in data["timeline"])
    fields.append(("outcomes", data["outcomes"]))
    hits = [f"{label}: {match[0]!r}" for label, value in fields for match in PREVIEW.finditer(value)]
    if hits:
        raise ValueError("Preview wording: " + ", ".join(hits))


def render(data):
    lint_copy(data)
    stories = {story["id"]: story for story in data["stories"]}
    if len(stories) != len(data["stories"]) or set(stories) != LEAD_COPY.keys() | CARD_COPY.keys() | BRIEF_COPY.keys():
        raise ValueError("Layout copy must cover every story exactly once.")
    briefs = sorted((stories[number] for number in BRIEF_COPY), key=lambda story: story["field"] == "Sport")
    counts = f'{len(stories)} STORIES · {len({story["region"] for story in stories.values()})} REGIONS · TIMES UTC'
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        rect(0, 0, PAGE, PAGE, PAPER),
        '<g id="masthead">', rect(0, 0, PAGE, 84, NAVY), rect(0, 84, PAGE, 2, ACCENT),
        text(LEFT, 49, data["date"], size=57, box=675, bold=True, serif=True, fill=WHITE, element_id="masthead-date"),
        text(RIGHT, 48, counts, size=18, box=345, bold=True, fill=GOLD, anchor="end", element_id="masthead-counts"),
        text(LEFT, 77, " · ".join(data["deck"]), size=18, box=RIGHT - LEFT, bold=True, fill=WHITE,
             element_id="masthead-deck"),
        "</g>",
        numbers_panel(),
    ]
    for i, number in enumerate(LEAD_COPY):
        parts.append(story_panel(stories[number], LEFT + (LEAD_WIDTH + GUTTER) * i, LEAD_TOP,
                                 LEAD_WIDTH, LEAD_HEIGHT))
    for i, number in enumerate(CARD_COPY):
        row, col = divmod(i, 4)
        parts.append(story_panel(stories[number], LEFT + (CARD_WIDTH + GUTTER) * col,
                                 CARD_TOP + (CARD_HEIGHT + CARD_ROW_GAP) * row, CARD_WIDTH, CARD_HEIGHT))
    parts.extend([brief_panel(briefs), timeline_panel(data["timeline"]), footer_panel(data), "</svg>"])
    return "\n".join(parts) + "\n"


def preview_png(png, destination, size):
    """Scale the finished entry as seen by the judge."""
    encoded = b64encode(png.read_bytes()).decode("ascii")
    wrapper = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{PAGE}" height="{PAGE}"><image width="{PAGE}" height="{PAGE}" '
               f'xlink:href="data:image/png;base64,{encoded}"/></svg>')
    subprocess.run(["rsvg-convert", "-w", str(size), "-o", str(destination)], input=wrapper.encode(), check=True)


def build():
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    page = render(data)
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as directory:
        stage = Path(directory)
        svg = stage / "page.svg"
        svg.write_text(page, encoding="utf-8")
        png = stage / "entry.png"
        subprocess.run(["rsvg-convert", "-o", str(png), str(svg)], check=True)
        if png.stat().st_size > 1_048_576:
            raise ValueError(f"Rendered PNG exceeds 1 MiB: {png.stat().st_size} bytes.")
        for size in (300, 512):
            preview_png(png, stage / f"preview{size}.png", size)
        png.replace(HERE.parent / png.name)
        for path in stage.iterdir():
            path.replace(OUT / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", type=Path, help=argparse.SUPPRESS)  # Accept the previous build invocation.
    parser.parse_args()
    build()
