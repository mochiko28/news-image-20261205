"""Build the newspaper SVG and rasterize it with librsvg."""

import argparse
import ctypes as ct
import json
import math
import re
import subprocess
from collections import Counter
from functools import lru_cache
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from scenes import DEFS, illustration

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PAGE = 1024
LEFT = 16
RIGHT = 1008
PAPER = "#f7f3ea"
NAVY = "#16223a"
INK = "#1d2738"
MUTED = "#474b53"
RULE = "#d5c9b6"
TINT = "#eee7d9"
ACCENT = "#962e35"
GOLD = "#f2c87b"
WHITE = "#fffdf7"
SMALL_TYPE = 12.5
CREDIT_TYPE = 11
FACT_TYPE = 13.5
CARD_TYPE = 19
BADGE_TYPE = 18
LEAD_SCENE = 110
CARD_SCENE = 66
LEAD_TOP = 120
LEAD_HEIGHT = 215
CARD_HEIGHTS = (143, 145, 128)
DATE_TOP = 977
TEXT_GAP = 3.2
CAP_HEIGHT = .75
HEADLINE_CLEARANCE = 4
PREVIEW = re.compile(r"\b(?:today|set\s+(?:for|to)|expected|scheduled|slated|to\s+hold)\b|\bwill(?=\s)",
                     re.IGNORECASE)
REGIONS = ("Europe", "Africa", "Middle East", "Asia", "Americas", "Oceania", "Global")
REGION_TAGS = dict(zip(REGIONS, ("EUR", "AFR", "M.E.", "ASIA", "AMER", "OCE", "GLB")))
STATUSES = {
    "CONFIRMED": ("#e1eadc", "#2e533c"),
    "OFFICIAL": ("#dce8ed", "#31526a"),
    "REPORTED": ("#f2e3c6", "#714710"),
    "CLAIM": (WHITE, ACCENT),
}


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
    def measure(value, size, bold=False, serif=False, italic=False):
        family = "FreeSerif" if serif else "FreeSans"
        style = (" Bold" if bold else "") + (" Italic" if italic else "")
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


def width(value, size, bold=False, serif=False, italic=False):
    return text_metrics(value, size, bold, serif, italic).advance


def wrap(value, size, box, bold=False, serif=False, italic=False):
    rows = []
    for paragraph in value.splitlines():
        current = ""
        for word in paragraph.split():
            if width(word, size, bold, serif, italic) > box:
                raise ValueError(f"Word too wide for {box}px at {size}px: {word!r}")
            candidate = f"{current} {word}".strip()
            if current and width(candidate, size, bold, serif, italic) > box:
                rows.append(current)
                current = word
            else:
                current = candidate
        if current:
            rows.append(current)
    return rows


def text(x, y, value, *, size, box, lines=1, step=None, bold=False, serif=False,
         italic=False, fill=INK, element_id=None, anchor="start", credit=False, scale_y=1):
    """Wrap at word boundaries and reject text outside its allotted space."""
    minimum = CREDIT_TYPE if credit else SMALL_TYPE
    if size < minimum:
        raise ValueError(f"Type below {minimum}px: {value!r}")
    rows = wrap(value, size, box, bold, serif, italic)
    if len(rows) > lines:
        raise ValueError(f"Text needs {len(rows)} lines, limit {lines}, width {box}px: {value!r}")
    element = f' id="{element_id}"' if element_id else ""
    style = ' font-family="FreeSerif"' if serif else ""
    style += ' font-style="italic"' if italic else ""
    style += ' class="source-credit"' if credit else ""
    if scale_y != 1:
        style += f' transform="scale(1 {scale_y:.6f})"'
    weight = "bold" if bold else "normal"
    step = step if step is not None else size * 1.06
    spans = "".join(
        f'<tspan x="{x}" y="{y / scale_y + i * step:.2f}">{escape(row)}</tspan>'
        for i, row in enumerate(rows)
    )
    return (f'<text{element}{style} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{spans}</text>')


def rect(x, y, w, h, fill, stroke="none", radius=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def line(x1, y1, x2, y2, color=RULE, thickness=1):
    return f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" fill="none" stroke="{color}" stroke-width="{thickness}"/>'


def chip_width(value):
    return math.ceil(width(value, SMALL_TYPE, True)) + 8


def chip(value, x, y, fill, color, stroke="none"):
    w = chip_width(value)
    return (
        rect(x, y, w, 16, fill, stroke, 2) +
        text(x + w / 2, y + 12, value, size=SMALL_TYPE, box=w - 6, bold=True,
             fill=color, anchor="middle")
    )


def kicker(story):
    return " · ".join(filter(None, (story["place"], story["field"]))).upper()


def story_copy(x, top, bottom, box, blocks, *, keep_headline_size):
    bounds = []
    for value, style in blocks:
        size, step = style["size"], style["step"]
        bold, serif = style.get("bold", False), style.get("serif", False)
        rows = wrap(value, size, box, bold, serif)
        metrics = [text_metrics(row, size, bold, serif) for row in rows]
        bounds.append((min(i * step + row.top for i, row in enumerate(metrics)),
                       max(i * step + row.bottom for i, row in enumerate(metrics))))

    fixed_count = int(keep_headline_size)
    fixed_height = sum(end - start for start, end in bounds[:fixed_count])
    available = bottom - top - fixed_height - (len(blocks) - 1) * TEXT_GAP
    if available <= 0:
        raise ValueError("No room for story details below the headline")
    fitted_scale = min(1, available / sum(end - start for start, end in bounds[fixed_count:]))
    parts = []
    for index, ((value, style), (start, end)) in enumerate(zip(blocks, bounds)):
        scale = 1 if index < fixed_count else fitted_scale
        parts.append(text(x, top - start * scale, value, box=box, scale_y=scale, **style))
        top += (end - start) * scale + TEXT_GAP
    return "".join(parts)


def story_panel(story, x, y, w, h):
    lead = story["tier"] == "lead"
    scene_h = LEAD_SCENE if lead else CARD_SCENE
    tx = x + 5
    body_w = w - 10
    number = str(story["id"])
    headline = story["headline"]
    if split := story.get("headline_break"):
        words = headline.split()
        headline = " ".join(words[:split]) + "\n" + " ".join(words[split:])
    blocks = [
        (headline, dict(size=24 if lead else CARD_TYPE, lines=2, step=22 if lead else 19,
                        bold=True, serif=True, element_id=f"headline-{number}")),
        (story["fact"], dict(size=FACT_TYPE, lines=4, step=13, fill=MUTED, element_id=f"fact-{number}")),
    ]
    if lead:
        blocks.append((f'WHY IT MATTERS · {story["why_it_matters"]}',
                       dict(size=FACT_TYPE, step=13, bold=True, fill=ACCENT, element_id=f"why-it-matters-{number}")))
    badge = story["badge"]
    if not badge:
        raise ValueError(f"Missing badge for story {number}")
    badge_w = math.ceil(width(badge.upper(), BADGE_TYPE, True)) + 12
    badge_x = x + w - badge_w - 4
    if badge_x < x + 30:
        raise ValueError(f"Badge overlaps story number for story {number}: {badge!r}")
    section = kicker(story)
    section_advance = width(section, SMALL_TYPE, True)
    scene_bottom = y + 1 + scene_h
    source_y = y + h - 3
    status = story["status"]
    source = story["source"]
    _, color = STATUSES[status]
    status_metrics = text_metrics(status, SMALL_TYPE, True)
    source_metrics = text_metrics(source, CREDIT_TYPE)
    # Leave a quarter pixel for rounding the headline baseline in the SVG.
    body_top = scene_bottom + HEADLINE_CLEARANCE + .25
    body_bottom = source_y + min(source_metrics.top, status_metrics.top) - TEXT_GAP
    parts = [
        f'<g id="story-{number}">',
        rect(x, y, w, h, WHITE, RULE),
        illustration(story["scene"], x + 1, y + 1, w - 2, scene_h),
        f'<g id="card-number-{number}">',
        f'<circle cx="{x + 14}" cy="{y + 14}" r="9" fill="{NAVY}" stroke="{WHITE}"/>',
        text(x + 14, y + 18.5, number, size=SMALL_TYPE, box=18, bold=True, fill=WHITE, anchor="middle"),
        "</g>",
        f'<g id="badge-{number}">',
        rect(badge_x, y + 4, badge_w, 22, NAVY, radius=3),
        text(badge_x + badge_w / 2, y + 20.5, badge.upper(), size=BADGE_TYPE, box=badge_w - 9,
             bold=True, fill=WHITE, anchor="middle"),
        "</g>",
        f'<g id="kicker-{number}">',
        rect(x + 1, scene_bottom - 16, math.ceil(section_advance) + 12, 16, NAVY),
        text(tx + 1, scene_bottom - 4, section, size=SMALL_TYPE, box=body_w, bold=True, fill=WHITE),
        "</g>",
        story_copy(tx, body_top, body_bottom, body_w, blocks, keep_headline_size=not lead),
        text(tx, source_y, source, size=CREDIT_TYPE, box=body_w - status_metrics.advance - 6,
             fill=MUTED, credit=True, element_id=f"source-{number}"),
        text(x + w - 5, source_y, status, size=SMALL_TYPE, box=status_metrics.advance,
             bold=True, fill=color, anchor="end"),
        "</g>",
    ]
    return "".join(parts)


def timeline_panel(timeline):
    start = LEFT + 116
    widths = [max(width(item["utc"], SMALL_TYPE, True), width(item["label"], SMALL_TYPE))
              for item in timeline]
    spacing = (RIGHT - start - sum(widths)) / len(timeline)
    if spacing < 9:
        raise ValueError("Timeline entries overflow the page.")
    parts = [rect(LEFT, 94, RIGHT - LEFT, 25, TINT),
             text(LEFT + 8, 111, "THE DAY IN UTC", size=SMALL_TYPE, box=106, bold=True, fill=ACCENT)]
    x = start
    for index, (item, box) in enumerate(zip(timeline, widths), 1):
        parts.extend([
            f'<g id="timeline-{index}">',
            line(x, 97, x, 116),
            text(x + 6, 104, item["utc"], size=SMALL_TYPE, box=box, bold=True),
            text(x + 6, 116, item["label"], size=SMALL_TYPE, box=box),
            "</g>",
        ])
        x += box + spacing
    return "".join(parts)


CARD_TOP = LEAD_TOP + LEAD_HEIGHT + 4
CARD_GAP = 4
LOWER_TOP = CARD_TOP + sum(CARD_HEIGHTS) + 2 * CARD_GAP + 3
MAP_WIDTH = 272
MAP_TOP = LOWER_TOP + 20
MAP_HEIGHT = DATE_TOP - MAP_TOP - 29
MAP_WEST, MAP_EAST = -125, 160
MAP_SOUTH, MAP_NORTH = -56, 75
PIN_OFFSETS = {
    "dam": (-9, -10),
    "intercept": (-22, 7),
    "tunnel": (0, -16),
    "podium": (-9, -23),
    "tanker": (27, 11),
    "mine": (26, -12),
    "guayaquil": (-10, 8),
    "tents": (-24, -2),
    "race": (0, 23),
}


def project(lon, lat):
    x = LEFT + MAP_WIDTH * (lon - MAP_WEST) / (MAP_EAST - MAP_WEST)
    y = MAP_TOP + MAP_HEIGHT * (MAP_NORTH - lat) / (MAP_NORTH - MAP_SOUTH)
    return x, y


def land_paths(land):
    for feature in land["features"]:
        geometry = feature["geometry"]
        if geometry["type"] == "Polygon":
            polygons = [geometry["coordinates"]]
        elif geometry["type"] == "MultiPolygon":
            polygons = geometry["coordinates"]
        else:
            raise ValueError(f"Unsupported land geometry: {geometry['type']}")

        for polygon in polygons:
            paths = []
            for ring in polygon:
                points = []
                for lon, lat, *_ in ring:
                    x, y = project(lon, lat)
                    if not points or math.dist(points[-1], (x, y)) >= 0.45:
                        points.append((x, y))
                if len(points) >= 3:
                    coordinates = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
                    paths.append(f"M{coordinates}Z")
            if paths:
                yield f'<path d="{" ".join(paths)}"/>'


def map_panel(illustrated, counts, land):
    right = LEFT + MAP_WIDTH
    bottom = MAP_TOP + MAP_HEIGHT
    parts = [
        rect(LEFT, LOWER_TOP, MAP_WIDTH, 18, NAVY),
        text(LEFT + 8, LOWER_TOP + 14, "STORY LOCATIONS", size=15, box=MAP_WIDTH - 16,
             bold=True, fill=WHITE),
        f'<clipPath id="map-clip">{rect(LEFT, MAP_TOP, MAP_WIDTH, MAP_HEIGHT, WHITE)}</clipPath>',
        '<g clip-path="url(#map-clip)">',
        rect(LEFT, MAP_TOP, MAP_WIDTH, MAP_HEIGHT, "#dfeaf0"),
    ]
    for lon in range(-90, MAP_EAST, 30):
        x, _ = project(lon, 0)
        parts.append(line(x, MAP_TOP, x, bottom, "#c9d9e3"))
    for lat in range(-30, MAP_NORTH, 30):
        _, y = project(0, lat)
        parts.append(line(LEFT, y, right, y, "#c9d9e3"))
    parts.extend(['<g fill="#d8c6a5" stroke="#aa997d" stroke-width=".55" fill-rule="evenodd">',
                  *land_paths(land), "</g></g>", rect(LEFT, MAP_TOP, MAP_WIDTH, MAP_HEIGHT, "none", RULE)])

    local = [story for story in illustrated if story["region"] != "Global"]
    global_stories = [story for story in illustrated if story["region"] == "Global"]
    global_pins = [(LEFT + 15, bottom - 15 - 22 * i) for i in range(len(global_stories))]
    anchors = [tuple(round(value, 2) for value in project(story["lon"], story["lat"])) for story in local]
    offsets = [PIN_OFFSETS.get(story["scene"], (0, 0)) for story in local]
    labels = [(ax + dx, ay + dy) for (ax, ay), (dx, dy) in zip(anchors, offsets)]

    for story, (ax, ay), (x, y) in zip(local, anchors, labels):
        if (ax, ay) != (x, y):
            parts.append(f'<g id="leader-{story["id"]}">')
            parts.append(line(ax, ay, x, y, NAVY, .9))
            parts.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="1" fill="{NAVY}"/>')
            parts.append("</g>")
    for story, (x, y) in zip(local + global_stories, labels + global_pins):
        number = str(story["id"])
        parts.extend([
            f'<g id="pin-{number}">',
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="9" fill="{ACCENT}" stroke="{WHITE}" stroke-width="1.2"/>',
            text(round(x, 2), y + 4, number, size=SMALL_TYPE, box=16, bold=True, fill=WHITE, anchor="middle"),
            "</g>",
        ])
        if story["region"] == "Global":
            parts.append(text(x + 13, y + 4, "GLOBAL " + story["place"].upper(),
                              size=SMALL_TYPE, box=124, bold=True))
    regions = [f"{name} {counts[name]}" for name in REGIONS if counts[name]]
    value = " · ".join([f"{len(counts)} REGIONS", *regions])
    parts.append(text(LEFT, bottom + 13, value, size=SMALL_TYPE, box=MAP_WIDTH, lines=2, step=13, fill=NAVY,
                      element_id="region-counts"))
    return "".join(parts)


BRIEF_TAG_WIDTH = 41


def brief_row(story, x, y, column, scale):
    number = story["id"]
    if "fact" in story:
        raise ValueError(f"Brief {number} must include all copy in its headline.")
    source_w = width(story["source"], CREDIT_TYPE)
    return "".join([
        f'<g id="brief-{number}">',
        text(x, y, REGION_TAGS[story["region"]], size=SMALL_TYPE, box=BRIEF_TAG_WIDTH,
             bold=True, fill=ACCENT, element_id=f"brief-region-{number}", scale_y=scale),
        text(x + BRIEF_TAG_WIDTH, y, story["headline"], size=SMALL_TYPE,
             box=column - source_w - BRIEF_TAG_WIDTH - 5, element_id=f"headline-{number}", scale_y=scale),
        text(x + column, y, story["source"], size=CREDIT_TYPE, box=column,
             fill=MUTED, anchor="end", credit=True, element_id=f"source-{number}", scale_y=scale),
        line(x, y + 3, x + column, y + 3, thickness=.45),
        "</g>",
    ])


def briefs_panel(stories):
    x = LEFT + MAP_WIDTH + 10
    gutter = 12
    column = (RIGHT - x - gutter) / 2
    first_y = LOWER_TOP + 29
    regular, wide = [], []
    ink_bounds = []
    for story in stories:
        headline = text_metrics(story["headline"], SMALL_TYPE)
        source = text_metrics(story["source"], CREDIT_TYPE)
        tag = text_metrics(REGION_TAGS[story["region"]], SMALL_TYPE, True)
        ink_bounds.extend((line.top, line.bottom) for line in (headline, source, tag))
        needed = headline.advance + source.advance + BRIEF_TAG_WIDTH + 5
        (regular if needed <= column else wide).append(story)
    split = (len(regular) + 1) // 2
    rows = split + len(wide)
    wide_gap = 1 if wide else 0
    step = min(15, (DATE_TOP - 4 - first_y - wide_gap) / max(1, rows - 1))
    if step < 12:
        raise ValueError(f"Briefs need {rows} rows, which exceeds the available space.")
    ink_height = max(bottom for _, bottom in ink_bounds) - min(top for top, _ in ink_bounds)
    scale = min(1, (step - TEXT_GAP) / ink_height)
    columns_y = first_y + len(wide) * step + wide_gap
    parts = ['<g id="briefs">', rect(x, LOWER_TOP, RIGHT - x, 18, NAVY),
             text(x + 8, LOWER_TOP + 14, "ALSO ON SATURDAY 5 DECEMBER", size=15, box=RIGHT - x - 16,
                  bold=True, fill=WHITE)]
    for row, story in enumerate(wide):
        parts.append(brief_row(story, x, first_y + row * step, RIGHT - x, scale))
    parts.append(line(x + column + gutter / 2, columns_y - 4,
                      x + column + gutter / 2, columns_y + (split - 1) * step + 2))
    for index, items in enumerate((regular[:split], regular[split:])):
        cx = x + index * (column + gutter)
        parts.append(f'<g id="brief-column-{index + 1}">')
        for row, story in enumerate(items):
            parts.append(brief_row(story, cx, columns_y + row * step, column, scale))
        parts.append("</g>")
    parts.append("</g>")
    return "".join(parts)


def date_panel(data):
    items = [f'{item["text"]} ({item["true_date"]})' for item in data["excluded"]]
    copy = data["date_check"] + " " + " · ".join(items)
    parts = [
        line(LEFT, DATE_TOP, RIGHT, DATE_TOP),
        text(LEFT, DATE_TOP + 15, "5 DECEMBER CHECK",
             size=SMALL_TYPE, box=185, bold=True, element_id="date-check-heading"),
        text(LEFT, DATE_TOP + 30, data["outcomes"], size=15, box=RIGHT - LEFT,
             bold=True, element_id="outcomes"),
        text(LEFT, DATE_TOP + 43, copy, size=SMALL_TYPE, box=RIGHT - LEFT, element_id="date-check"),
        '<g id="status-legend">',
    ]
    x = LEFT + 185
    for status, label in (
        ("CONFIRMED", "(2+ outlets)"),
        ("OFFICIAL", "(government/agency)"),
        ("REPORTED", "(one outlet or local count)"),
        ("CLAIM", "(one side, unverified)"),
    ):
        fill, color = STATUSES[status]
        parts.append(chip(status, x, DATE_TOP + 3, fill, color, color if status == "CLAIM" else "none"))
        x += chip_width(status) + 4
        parts.append(text(x, DATE_TOP + 15, label, size=SMALL_TYPE, box=RIGHT - x, fill=INK))
        x += width(label, SMALL_TYPE) + 12
    parts.append("</g>")
    return "".join(parts)


def lint_copy(data):
    fields = [(f'story {story["id"]} {field}', story[field])
              for story in data["stories"] for field in ("headline", "fact", "why_it_matters") if field in story]
    fields.extend(("masthead deck", value) for value in data["deck"])
    fields.extend(("timeline", item["label"]) for item in data["timeline"])
    fields.append(("outcomes", data["outcomes"]))
    hits = [f"{label}: {match[0]!r}" for label, value in fields for match in PREVIEW.finditer(value)]
    if hits:
        raise ValueError("Preview wording: " + ", ".join(hits))


def render(data, land):
    lint_copy(data)
    stories = data["stories"]
    leads, cards, briefs = (
        [story for story in stories if story["tier"] == tier]
        for tier in ("lead", "card", "brief")
    )
    if not (len(leads) == 3 and len(cards) == 12 and briefs
            and len(stories) == len(leads + cards + briefs)):
        raise ValueError("Layout requires 3 leads, 12 cards and a briefs list.")
    briefs.sort(key=lambda story: story["field"] == "Sport")
    regions = Counter(story["region"] for story in stories)
    counts = f"{len(stories)} STORIES · {len(regions)} REGIONS · ALL TIMES UTC"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(0, 0, PAGE, 92, NAVY),
        rect(0, 92, PAGE, 2, ACCENT),
        text(LEFT, 14, "THE WORLD IN ONE DAY", size=SMALL_TYPE, box=300, bold=True, fill=GOLD),
        text(RIGHT, 14, counts, size=SMALL_TYPE, box=420, bold=True, fill="#e2e9f4", anchor="end",
             element_id="masthead-counts"),
        text(LEFT - 2, 61, data["date"], size=68, box=RIGHT - LEFT, bold=True,
             serif=True, fill=WHITE, element_id="masthead-date"),
        text(LEFT, 86, " · ".join(data["deck"]),
             size=18, box=RIGHT - LEFT, bold=True, fill=WHITE, element_id="masthead-deck"),
        timeline_panel(data["timeline"]),
    ]
    for i, story in enumerate(leads):
        parts.append(story_panel(story, LEFT + 333 * i, LEAD_TOP, 326, LEAD_HEIGHT))
    for i, story in enumerate(cards):
        row, col = divmod(i, 4)
        y = CARD_TOP + sum(CARD_HEIGHTS[:row]) + CARD_GAP * row
        parts.append(story_panel(story, LEFT + 250 * col, y, 242, CARD_HEIGHTS[row]))
    parts.extend([
        map_panel(leads + cards, regions, land),
        briefs_panel(briefs),
        date_panel(data),
        "</svg>",
    ])
    return "\n".join(parts) + "\n"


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
        preview = stage / "preview300.png"
        subprocess.run(["rsvg-convert", "-o", str(png), str(svg)], check=True)
        subprocess.run(["rsvg-convert", "-w", "300", "-o", str(preview), str(svg)], check=True)
        if png.stat().st_size > 1_048_576:
            raise ValueError(f"Rendered PNG exceeds 1 MiB: {png.stat().st_size} bytes.")
        png.replace(HERE.parent / "entry.png")
        svg.replace(OUT / svg.name)
        preview.replace(OUT / preview.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", required=True, type=Path, help="land GeoJSON FeatureCollection")
    build(parser.parse_args().land)
