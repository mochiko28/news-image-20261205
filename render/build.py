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
from struct import unpack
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
DEFAULT_LAND = Path("/work/.tmp/data/ne_110m_land.geojson")
MAX_BYTES = 200_000
NUMBERS_TOP, NUMBER_HEIGHT = 106, 45
TIMELINE_TOP, TIMELINE_HEIGHT = 154, 32
LEAD_TOP, LEAD_WIDTH, LEAD_HEIGHT, LEAD_SCENE = 189, 328, 209, 64
CARD_TOP, CARD_HEIGHT, CARD_SCENE, CARD_GAP = 406, 167, 54, 7.5
CARD_ROW_WIDTHS = ((194,) * 5, (194, 194, 180.5, 216, 185.5))
BOTTOM_TOP, BOTTOM_HEIGHT, MAP_WIDTH = 756, 194, 390
BRIEF_LEFT = LEFT + MAP_WIDTH + GUTTER
DATE_CHECK_TOP, DATE_CHECK_HEIGHT = 960, 34
FOOTER_BASELINE = 1010
CAP_HEIGHT = .75
MIN_TYPE, SMALL_TYPE = 12.5, 11
PAPER = "#f6f3ec"
WHITE = "#fffdf7"
NAVY = "#172b3e"
MUTED = "#465365"
RULE = "#d7d1c6"
FRAME = "#e1dbce"
WARM = "#ede7dc"
ACCENT = "#9b352f"
WATER, LAND, LAND_EDGE = "#eaf0ed", "#d0ddd2", "#afc2b6"
BRIEF_RULE, BRIEF_SOURCE = "#405264", "#d0dce7"

REGION_COLORS = {
    "Europe": ("#8a3e39", "#ffb5a7"),
    "Middle East": ("#88541f", "#f7c985"),
    "Africa": ("#31654e", "#a8ddbd"),
    "Asia": ("#42618a", "#bad4fd"),
    "Americas": ("#634b80", "#dfc8fc"),
    "Oceania": ("#2a6372", "#97d9e9"),
    "Global": ("#3e566d", "#c6d8e6"),
}
STATUSES = {
    "CONFIRMED": ("#d8e8cf", "#294732"),
    "OFFICIAL": ("#d7e8ef", "#25445a"),
    "REPORTED": ("#f7e1af", "#603a12"),
    "CLAIM": ("#f8dcd6", "#872e32"),
}
NUMBERS = (
    (1, "12", "Killed in Ukraine\n(at least)", "Europe"),
    (1, "123", "Drones launched\nby Russia", "Europe"),
    (10, "8", "Hostages killed\nat Reko Diq", "Asia"),
    (4, "1961", "Last US military\nexecution", "Americas"),
    (2, "1.1m", "Gambians on\nthe voter rolls", "Africa"),
    (72, "3–0", "Chelsea win\nover Liverpool", "Europe"),
)
# Give the new page colors exact entries while retaining the scene palette.
PAGE_COLORS = (
    PAPER, WHITE, NAVY, MUTED, RULE, FRAME, WARM, ACCENT, WATER, LAND, LAND_EDGE,
    BRIEF_RULE, BRIEF_SOURCE, "#c7bdad", "#d9e5e0",
    *(color for pair in REGION_COLORS.values() for color in pair),
    *(color for pair in STATUSES.values() for color in pair),
)
PALETTE = tuple(dict.fromkeys((*[unpack("3B", bytes.fromhex(color[1:])) for color in PAGE_COLORS],
                               *ISSUE_PALETTE)))[:256]
KICKER = "THE WORLD IN ONE DAY · EVERY STORY HAPPENED OR WAS FIRST REPORTED SAT 5 DEC 2026 · TIMES UTC"
LEGEND = "CONFIRMED 2+ outlets · OFFICIAL govt/agency · REPORTED single source · CLAIM unverified"
PREVIEW = re.compile(r"\b(?:today|set\s+(?:for|to)|expected|scheduled|slated|to\s+hold)\b|\bwill(?=\s)",
                     re.IGNORECASE)

# Nearby locations get separate labels linked to their geographic anchors.
PIN_OFFSETS = {
    1: (0, -11), 2: (0, 0), 3: (24, -13), 4: (-8, 0), 5: (4, 23),
    6: (-23, 3), 7: (25, 10), 8: (10, -8), 9: (0, -7), 10: (3, -27),
    11: (-12, 13), 12: (8, 30), 13: (0, 12),
}
PIN_RADIUS = 8.5
MAP_X, MAP_Y, MAP_SPAN, MAP_LAT_SCALE = LEFT + 10, BOTTOM_TOP + 28, MAP_WIDTH - 20, 1.04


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
    if size < SMALL_TYPE:
        raise ValueError(f"Type below {SMALL_TYPE}px: {value!r}")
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


def marker(number, cx, cy, radius, size, fill, ink, *, element_id):
    return "".join([
        f'<g id="{element_id}">',
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{fill}"/>',
        text(cx, cy + size * .35, str(number), size=size, box=radius * 2, bold=True,
             fill=ink, anchor="middle"),
        "</g>",
    ])


def masthead(data):
    total = len(data["stories"])
    continents = {story["continent"] for story in data["stories"] if story["continent"]}
    badge_x, badge_y, badge_width, badge_height = 762, 35, 250, 47
    return "".join([
        '<g id="masthead">',
        text(LEFT, 24, KICKER, size=13, box=RIGHT - LEFT, bold=True, fill=ACCENT, element_id="masthead-kicker"),
        text(LEFT, 72, data["date"], size=50, box=760, bold=True, serif=True, element_id="masthead-date"),
        text(LEFT, 96, " · ".join(data["deck"]), size=15, box=RIGHT - LEFT, bold=True, element_id="masthead-deck"),
        '<g id="masthead-badge">',
        rect(badge_x, badge_y, badge_width, badge_height, NAVY, 2),
        rect(badge_x + 1, badge_y + 1, badge_width - 2, badge_height - 2, PAPER, 1),
        text(badge_x + badge_width / 2, 56, f"{total} STORIES · {len(continents)} CONTINENTS",
             size=16, box=badge_width - 14, bold=True, anchor="middle", element_id="masthead-counts"),
        text(badge_x + badge_width / 2, 73, "ALL FROM 5 DEC 2026", size=12.5, box=badge_width - 14,
             bold=True, fill=ACCENT, anchor="middle"),
        "</g>",
        line(LEFT, 102, RIGHT, 102, NAVY, 1),
        "</g>",
    ])


def numbers_panel():
    cell = (RIGHT - LEFT) / len(NUMBERS)
    parts = ['<g id="saturday-numbers">', rect(LEFT, NUMBERS_TOP, RIGHT - LEFT, NUMBER_HEIGHT, WARM)]
    for number, (_, value, caption, region) in enumerate(NUMBERS, 1):
        x = LEFT + (number - 1) * cell
        label_x = x + 10 + width(value, 24, True) + 10
        parts.extend([
            f'<g id="number-tile-{number}">',
            text(x + 10, NUMBERS_TOP + 31, value, size=24, box=70, bold=True, fill=REGION_COLORS[region][0]),
            text(label_x, NUMBERS_TOP + 18, caption, size=12.5, box=x + cell - label_x - 6, lines=2, step=14),
            '</g>',
        ])
        if number < len(NUMBERS):
            parts.append(line(x + cell, NUMBERS_TOP + 7, x + cell, NUMBERS_TOP + NUMBER_HEIGHT - 7, "#c7bdad", 1))
    parts.append('</g>')
    return ''.join(parts)


def timeline_panel(events):
    axis_left, axis_right = LEFT + 118, RIGHT - 6
    axis_y = TIMELINE_TOP + 16
    cell = (axis_right - axis_left) / len(events)
    parts = [
        '<g id="utc-timeline">',
        rect(LEFT, TIMELINE_TOP, RIGHT - LEFT, TIMELINE_HEIGHT, PAPER),
        text(LEFT + 6, axis_y + 4, "THE DAY IN UTC", size=12.5, box=108,
             bold=True, fill=ACCENT, element_id="timeline-heading"),
        line(axis_left, axis_y, axis_right, axis_y, NAVY, .75),
    ]
    for index, event in enumerate(events, 1):
        x = axis_left + (index - .5) * cell
        parts.extend([
            f'<g id="timeline-event-{index}">',
            f'<circle cx="{x}" cy="{axis_y}" r="2.25" fill="{ACCENT}"/>',
            text(x, axis_y - 4, event["utc"], size=12.5, box=cell - 4, bold=True, anchor="middle"),
            text(x, axis_y + 13, event["label"], size=12.5, box=cell - 4, anchor="middle"),
            '</g>',
        ])
    return "".join([*parts, '</g>'])


def card_layout(stories):
    for number, story in enumerate(stories, 1):
        lead = number <= 3
        if lead:
            x, y = LEFT + (number - 1) * (LEAD_WIDTH + GUTTER), LEAD_TOP
            yield number, story, (x, y, LEAD_WIDTH, LEAD_HEIGHT), LEAD_SCENE
        else:
            row, col = divmod(number - 4, 5)
            widths = CARD_ROW_WIDTHS[row]
            x = LEFT + sum(widths[:col]) + col * CARD_GAP
            y = CARD_TOP + row * (CARD_HEIGHT + GUTTER)
            scene_height = 43 if story["scene"] == "tanker" else CARD_SCENE
            yield number, story, (x, y, widths[col], CARD_HEIGHT), scene_height


def story_panel(number, story, bounds, scene_height):
    x, y, w, h = bounds
    lead = story["tier"] == "lead"
    tanker = story["scene"] == "tanker"
    color = REGION_COLORS[story["region"]][0]
    tag_size, tag_height = (14, 21) if lead else (12.5, 17)
    tag_width = math.ceil(width(story["tag"], tag_size, True)) + 12
    tag_x = x + (31 if tanker else max(37 if lead else 29, w - tag_width - 7))
    status = story["status"]
    status_width = math.ceil(width(status, 12.5, True)) + 6
    status_x = x + w - status_width - 5
    inset = 10 if lead else 5 if tanker else 7
    box = w - inset * 2
    body_x = x + inset
    footer_source = f'5 Dec · {story.get("footer_source", story["source"])}'
    headline_y, deck_y = (107, 148) if lead else (74, 108) if tanker else (91, 124)
    parts = [
        f'<g id="story-{number}" data-story="{story["id"]}">',
        rect(x, y, w, h, FRAME),
        rect(x + 1, y + 1, w - 2, h - 2, WHITE),
        illustration(story["scene"], x, y, w, scene_height, story["id"]),
        marker(number, x + (21 if lead else 16), y + (21 if lead else 16), 13 if lead else 10,
               17 if lead else 12.5, WHITE, NAVY, element_id=f"card-number-{number}"),
        chip(story["tag"], tag_x, y + 7, tag_width, tag_height, tag_size,
             color, WHITE, element_id=f"tag-{number}"),
        text(body_x, y + scene_height + (15 if tanker else 17), f'{story["place"]} · {story["field"]}'.upper(),
             size=12.5, box=box, bold=True, fill=color, element_id=f"region-{number}"),
        text(body_x, y + headline_y, story["headline"], size=22 if lead else 16.5,
             box=box, lines=2, step=23 if lead else 17, bold=True, serif=True, element_id=f"headline-{number}"),
        text(body_x, y + deck_y, story["deck"], size=13.5 if lead else 12.5 if tanker else 13,
             box=box, lines=3 if tanker else 2, step=15 if lead else 14, element_id=f"deck-{number}"),
        line(body_x, y + h - 22.5, x + w - inset, y + h - 22.5, RULE, .8),
        text(body_x, y + h - 6.5, footer_source, size=SMALL_TYPE if tanker else 12.5, box=status_x - body_x - 2,
             fill=MUTED, element_id=f"source-{number}"),
        chip(status, status_x, y + h - 20, status_width, 17, 12.5, *STATUSES[status], element_id=f"status-{number}"),
    ]
    if lead:
        label = "WHY IT MATTERS"
        fact_x = body_x + width(label, 12.5, True) + 7
        parts.extend([
            text(body_x, y + 180, label, size=12.5, box=fact_x - body_x, bold=True, fill=color,
                 element_id=f"why-label-{number}"),
            text(fact_x, y + 180, story["why_it_matters"], size=13, box=x + w - inset - fact_x,
                 element_id=f"why-{number}"),
        ])
    parts.append("</g>")
    return "".join(parts)


def project(lon, lat):
    return MAP_X + (lon + 180) / 360 * MAP_SPAN, MAP_Y + (84 - lat) * MAP_LAT_SCALE


def land_paths(data):
    for feature in data["features"]:
        shape = feature["geometry"]
        polygons = [shape["coordinates"]] if shape["type"] == "Polygon" else shape["coordinates"]
        for polygon in polygons:
            if max(lat for ring in polygon for _, lat in ring) < -59:
                continue
            rings = []
            for ring in polygon:
                points = "L".join(f"{x:.2f},{y:.2f}" for x, y in (project(lon, lat) for lon, lat in ring))
                rings.append(f"M{points}Z")
            yield f'<path d="{"".join(rings)}"/>'


def pin_position(number, story):
    if story["continent"] is None:
        return None, (LEFT + 22, BOTTOM_TOP + BOTTOM_HEIGHT - 18)
    x, y = project(story["lon"], story["lat"])
    dx, dy = PIN_OFFSETS[number]
    return (x, y), (x + dx, y + dy)


def map_panel(stories, land):
    parts = [
        '<g id="world-map">',
        rect(LEFT, BOTTOM_TOP, MAP_WIDTH, BOTTOM_HEIGHT, WATER, 2),
        text(LEFT + 9, BOTTOM_TOP + 18, f"WHERE IT HAPPENED · PINS 1–{len(stories)}", size=14,
             box=MAP_WIDTH - 18, bold=True, element_id="map-heading"),
        f'<defs><clipPath id="map-clip">{rect(MAP_X, MAP_Y, MAP_SPAN, 150, WATER)}</clipPath></defs>',
        '<g clip-path="url(#map-clip)">',
    ]
    for latitude in (-45, 0, 45):
        x, y = project(-180, latitude)
        parts.append(line(x, y, x + MAP_SPAN, y, "#d9e5e0", .7))
    for longitude in (-120, -60, 0, 60, 120):
        x, y = project(longitude, 84)
        parts.append(line(x, y, x, y + 150, "#d9e5e0", .7))
    parts.extend([f'<g id="map-land" fill="{LAND}" stroke="{LAND_EDGE}" stroke-width=".65" fill-rule="evenodd">',
                  *land_paths(land), "</g></g>"])
    for number, story in enumerate(stories, 1):
        anchor, (cx, cy) = pin_position(number, story)
        if anchor and anchor != (cx, cy):
            ax, ay = anchor
            parts.extend([line(ax, ay, cx, cy, NAVY, 1),
                          f'<circle id="map-anchor-{number}" cx="{ax}" cy="{ay}" r="1.7" fill="{NAVY}"/>'])
    for number, story in enumerate(stories, 1):
        anchor, (cx, cy) = pin_position(number, story)
        color = REGION_COLORS[story["region"]][0]
        if anchor is None:
            parts.extend([rect(cx - 12, cy - 11, 156, 22, WHITE, 2),
                          text(cx + 13, cy + 4.25, "GLOBAL MARKETS", size=12.5, box=127, bold=True,
                               element_id="map-global-label")])
        parts.append(marker(number, cx, cy, PIN_RADIUS, SMALL_TYPE, color, WHITE, element_id=f"map-pin-{number}"))
    parts.append("</g>")
    return "".join(parts)


def brief_layout(stories):
    rows = (len(stories) + 1) // 2
    column_width = (RIGHT - BRIEF_LEFT - 29) / 2
    for index, story in enumerate(stories):
        col, row = divmod(index, rows)
        x = BRIEF_LEFT + 10 + col * (column_width + 9)
        y = BOTTOM_TOP + 34 + row * 14.2
        yield index + 14, story, x, y, column_width


def brief_panel(stories):
    parts = [
        '<g id="briefs">',
        rect(BRIEF_LEFT, BOTTOM_TOP, RIGHT - BRIEF_LEFT, BOTTOM_HEIGHT, NAVY, 2),
        text(BRIEF_LEFT + 10, BOTTOM_TOP + 19, f"ALSO ON SATURDAY 5 DECEMBER — {len(stories)} MORE",
             size=15, box=RIGHT - BRIEF_LEFT - 20, bold=True, fill=WHITE, element_id="briefs-heading"),
    ]
    for number, story, x, y, column_width in brief_layout(stories):
        label = f'{number} {story["label"]}'
        fact_x = x + width(label, 13, True) + 5
        source_right = x + column_width
        source = story.get("brief_source")
        fact_right = source_right - width(source, SMALL_TYPE) - 3 if source else source_right
        parts.extend([
            f'<g id="brief-{number}" data-story="{story["id"]}">',
            line(x, y - 11, source_right, y - 11, BRIEF_RULE, .7),
            text(x, y, label, size=13, box=fact_x - x, bold=True, fill=REGION_COLORS[story["region"]][1],
                 element_id=f"brief-region-{number}"),
            text(fact_x, y, story["brief"], size=13, box=fact_right - fact_x,
                 fill=WHITE, element_id=f"brief-fact-{number}"),
        ])
        if source:
            parts.append(text(source_right, y, source, size=SMALL_TYPE, box=source_right - fact_right,
                              fill=BRIEF_SOURCE, anchor="end", element_id=f"brief-source-{number}"))
        parts.append("</g>")
    parts.append("</g>")
    return "".join(parts)


def date_check_panel(data):
    exclusions = [f'{item["text"]} ({item["true_date"]})' for item in data["excluded"]]
    label = "DATE CHECK — LEFT OUT, NOT 5 DEC"
    copy = " · ".join(exclusions[:3]) + " ·\n" + " · ".join(exclusions[3:])
    copy_x = LEFT + 26 + width(label, 13, True)
    return "".join([
        '<g id="date-check">',
        rect(LEFT, DATE_CHECK_TOP, RIGHT - LEFT, DATE_CHECK_HEIGHT, WARM, 2),
        text(LEFT + 9, DATE_CHECK_TOP + 22, label, size=13, box=copy_x - LEFT - 14,
             bold=True, fill=ACCENT, element_id="date-check-heading"),
        line(copy_x - 8, DATE_CHECK_TOP + 6, copy_x - 8, DATE_CHECK_TOP + 28, "#c7bdad", 1),
        text(copy_x, DATE_CHECK_TOP + 13, copy, size=12.5, box=RIGHT - copy_x - 8, lines=2, step=15,
             element_id="date-check-exclusions"),
        "</g>",
    ])


def render(data, land):
    stories = data["stories"]
    cards, briefs = stories[:13], stories[13:]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        rect(0, 0, PAGE, PAGE, PAPER),
        masthead(data),
        numbers_panel(),
        timeline_panel(data["timeline"]),
    ]
    parts.extend(story_panel(*card) for card in card_layout(cards))
    parts.extend([
        map_panel(cards, land),
        brief_panel(briefs),
        date_check_panel(data),
        text(LEFT, FOOTER_BASELINE, LEGEND, size=SMALL_TYPE, box=RIGHT - LEFT, fill=MUTED,
             element_id="status-legend"),
        "</svg>",
    ])
    return "\n".join(parts) + "\n"

def preview_png(png, destination, size):
    """Scale the finished entry as seen by the judge."""
    encoded = b64encode(png.read_bytes()).decode("ascii")
    wrapper = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'width="{PAGE}" height="{PAGE}"><image width="{PAGE}" height="{PAGE}" '
               f'xlink:href="data:image/png;base64,{encoded}"/></svg>')
    subprocess.run(["rsvg-convert", "-w", str(size), "-o", str(destination)], input=wrapper.encode(), check=True)
    if destination.stat().st_size > MAX_BYTES:
        destination.write_bytes(indexed_png(destination.read_bytes(), PALETTE))


def build(land_path):
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    land = json.loads(land_path.read_text(encoding="utf-8"))
    page = render(data, land)
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as directory:
        stage = Path(directory)
        svg = stage / "page.svg"
        svg.write_text(page, encoding="utf-8")
        png = stage / "entry.png"
        subprocess.run(["rsvg-convert", "-o", str(png), str(svg)], check=True)
        png.write_bytes(indexed_png(png.read_bytes(), PALETTE, compact=True))
        if png.stat().st_size > MAX_BYTES:
            raise ValueError(f"Rendered PNG exceeds {MAX_BYTES:,} bytes: {png.stat().st_size} bytes.")
        for size in (300, 512):
            preview_png(png, stage / f"preview{size}.png", size)
        png.replace(HERE.parent / png.name)
        for path in stage.iterdir():
            path.replace(OUT / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", type=Path, default=DEFAULT_LAND, help="Natural Earth land GeoJSON")
    build(parser.parse_args().land)
