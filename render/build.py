"""Build the newspaper SVG and rasterize it with librsvg."""

import argparse
import ctypes as ct
import json
import math
import subprocess
from collections import Counter
from functools import lru_cache
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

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
SMALL_TYPE = 11.5
CARD_TYPE = 21
BRIEF_TYPE = 12
REGIONS = ("Europe", "Africa", "Middle East", "Asia", "Americas", "Oceania", "Global")
STATUSES = {
    "CONFIRMED": ("#e1eadc", "#2e533c"),
    "OFFICIAL": ("#dce8ed", "#31526a"),
    "REPORTED": ("#f2e3c6", "#714710"),
    "CLAIM": (WHITE, ACCENT),
}


def text_measurer():
    """Use the same Pango font advances as the SVG rasterizer."""
    pango = ct.CDLL("libpango-1.0.so.0")
    cairo = ct.CDLL("libpangocairo-1.0.so.0")
    gobject = ct.CDLL("libgobject-2.0.so.0")

    def bind(library, name, result, *arguments):
        function = getattr(library, name)
        function.restype = result
        function.argtypes = arguments
        return function

    pointer = ct.c_void_p
    font_map = bind(cairo, "pango_cairo_font_map_get_default", pointer)()
    context = bind(pango, "pango_font_map_create_context", pointer, pointer)(font_map)
    bind(pango, "pango_context_set_round_glyph_positions", None, pointer, ct.c_int)(context, 0)
    layout = bind(pango, "pango_layout_new", pointer, pointer)(context)
    bind(gobject, "g_object_unref", None, pointer)(context)
    describe = bind(pango, "pango_font_description_from_string", pointer, ct.c_char_p)
    set_font = bind(pango, "pango_layout_set_font_description", None, pointer, pointer)
    free = bind(pango, "pango_font_description_free", None, pointer)
    set_text = bind(pango, "pango_layout_set_text", None, pointer, ct.c_char_p, ct.c_int)
    integer_pointer = ct.POINTER(ct.c_int)
    get_size = bind(pango, "pango_layout_get_size", None, pointer, integer_pointer, integer_pointer)

    @lru_cache(maxsize=2048)
    def measure(value, size, bold=False, serif=False, italic=False):
        family = "FreeSerif" if serif else "FreeSans"
        style = (" Bold" if bold else "") + (" Italic" if italic else "")
        font = describe(f"{family}{style} {size}px".encode())
        set_font(layout, font)
        free(font)
        set_text(layout, value.encode(), -1)
        advance = ct.c_int()
        get_size(layout, ct.byref(advance), None)
        return advance.value / 1024

    return measure


width = text_measurer()


def text(x, y, value, *, size, box, lines=1, step=None, bold=False, serif=False,
         italic=False, fill=INK, element_id=None, anchor="start"):
    """Wrap at word boundaries and reject text outside its allotted space."""
    if size < SMALL_TYPE:
        raise ValueError(f"Type below {SMALL_TYPE}px: {value!r}")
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
    if len(rows) > lines:
        raise ValueError(f"Text needs {len(rows)} lines, limit {lines}, width {box}px: {value!r}")
    element = f' id="{element_id}"' if element_id else ""
    style = ' font-family="FreeSerif"' if serif else ""
    style += ' font-style="italic"' if italic else ""
    weight = "bold" if bold else "normal"
    step = step if step is not None else size * 1.06
    spans = "".join(
        f'<tspan x="{x}" y="{y + i * step:.2f}">{escape(row)}</tspan>'
        for i, row in enumerate(rows)
    )
    return (f'<text{element}{style} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{spans}</text>')


def rect(x, y, w, h, fill, stroke="none", radius=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def line(x1, y1, x2, y2, color=RULE, thickness=1):
    return f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" fill="none" stroke="{color}" stroke-width="{thickness}"/>'


def chip_width(value, compact=False):
    return math.ceil(width(value, SMALL_TYPE, True)) + (6 if compact else 12)


def chip(value, x, y, fill, color, stroke="none", *, compact=False):
    w = chip_width(value, compact)
    return (
        rect(x, y, w, 14 if compact else 16, fill, stroke, 2) +
        text(x + w / 2, y + (11 if compact else 12), value, size=SMALL_TYPE, box=w - 6, bold=True,
             fill=color, anchor="middle")
    )


def kicker(story):
    return " · ".join(filter(None, (story["place"], story["field"]))).upper()


def story_panel(story, x, y, w, *, lead=False):
    h = 165 if lead else 138
    scene_h = 52 if lead else 47
    tx = x + 7
    body_w = w - 14
    number = str(story["id"])
    headline = story["headline"]
    if split := story.get("headline_break"):
        words = headline.split()
        headline = " ".join(words[:split]) + "\n" + " ".join(words[split:])
    single_line_card = not lead and "\n" not in headline and width(headline, CARD_TYPE, True, True) <= body_w
    headline_y = 82 if lead else 80 if single_line_card else 78
    parts = [
        f'<g id="story-{number}">',
        rect(x, y, w, h, WHITE, RULE),
        illustration(story["scene"], x + 1, y + 1, w - 2, scene_h),
        f'<circle cx="{x + 16}" cy="{y + 15}" r="9.5" fill="{NAVY}" stroke="{WHITE}"/>',
        text(x + 16, y + 19, number, size=SMALL_TYPE, box=17, bold=True, fill=WHITE, anchor="middle"),
        text(tx, y + scene_h + 13, kicker(story),
             size=12, box=body_w, bold=True, fill=ACCENT),
        text(tx, y + headline_y, headline,
             size=25 if lead else CARD_TYPE, box=body_w, lines=2,
             step=22 if lead else 19, bold=True, serif=True, element_id=f'headline-{number}'),
    ]
    if lead:
        tag = story["tag"]
        parts.append(chip(tag, x + w - 7 - chip_width(tag), y + 7, ACCENT, WHITE))
        parts.append(text(tx, y + 116, story["fact"], size=12, box=body_w, lines=4, step=11.5, fill=MUTED,
                          element_id=f"fact-{number}"))
    else:
        parts.append(text(tx, y + (101 if single_line_card else 110), story["fact"], size=12, box=body_w,
                          lines=2, step=13, fill=MUTED, element_id=f"fact-{number}"))
    status = story["status"]
    fill, color = STATUSES[status]
    chip_x = x + w - 6 - chip_width(status, compact=True)
    parts.extend([
        text(tx, y + h - 4, story["source"], size=SMALL_TYPE, box=chip_x - tx - 3, fill=MUTED),
        chip(status, chip_x, y + h - 15, fill, color, color if status == "CLAIM" else "none", compact=True),
        "</g>",
    ])
    return "".join(parts)


def timeline_panel(timeline):
    start = LEFT + 108
    widths = [max(width(item["utc"], SMALL_TYPE, True), width(item["label"], SMALL_TYPE))
              for item in timeline]
    spacing = (RIGHT - start - sum(widths)) / len(timeline)
    if spacing < 12:
        raise ValueError("Timeline entries overflow the page.")
    parts = [rect(LEFT, 166, RIGHT - LEFT, 30, TINT),
             text(LEFT + 8, 184, "THE DAY IN UTC", size=SMALL_TYPE, box=98, bold=True, fill=ACCENT)]
    x = start
    for index, (item, box) in enumerate(zip(timeline, widths), 1):
        parts.extend([
            f'<g id="timeline-{index}">',
            line(x, 170, x, 192),
            text(x + 7, 178, item["utc"], size=SMALL_TYPE, box=box, bold=True),
            text(x + 7, 191, item["label"], size=SMALL_TYPE, box=box),
            "</g>",
        ])
        x += box + spacing
    return "".join(parts)


def numbers_panel(numbers):
    spacing = (RIGHT - LEFT) / len(numbers)
    parts = [text(LEFT, 111, "SATURDAY IN NUMBERS", size=SMALL_TYPE, box=175, bold=True, fill=ACCENT),
             line(LEFT, 114, RIGHT, 114)]
    for i, stat in enumerate(numbers):
        x = LEFT + i * spacing
        inset = 0 if i == 0 else 11
        figure = stat["display"]
        number_x = x + inset + width(figure, 28, True, True) + 4
        if i:
            parts.append(line(x, 118, x, 162))
        parts.extend([
            f'<g id="number-{i + 1}">',
            text(x + inset, 137, figure, size=28, box=spacing - inset - 14,
                 bold=True, serif=True, element_id=f"figure-{i + 1}"),
            text(x + inset, 150, "\n".join(stat["caption"]), size=SMALL_TYPE,
                 box=spacing - 16, lines=2, step=12),
            "</g>",
            text(number_x, 125, str(stat["story_id"]), size=SMALL_TYPE,
                 box=x + spacing - 6 - number_x, bold=True, fill=ACCENT, element_id=f"number-ref-{i + 1}"),
        ])
    return "".join(parts)


LOWER_TOP = 797
MAP_WIDTH = 459
MAP_TOP = LOWER_TOP + 23
MAP_HEIGHT = 128
MAP_WEST, MAP_EAST = -110, 145
MAP_SOUTH, MAP_NORTH = -16, 70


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


def distance_to_segment(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length_squared = dx * dx + dy * dy
    if not length_squared:
        return math.dist(point, start)
    along = ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length_squared
    fraction = max(0, min(1, along))
    return math.dist(point, (start[0] + fraction * dx, start[1] + fraction * dy))


def map_panel(illustrated, stories, land):
    right = LEFT + MAP_WIDTH
    bottom = MAP_TOP + MAP_HEIGHT
    parts = [
        rect(LEFT, LOWER_TOP, MAP_WIDTH, 20, NAVY),
        text(LEFT + 8, LOWER_TOP + 15, "WHERE IT HAPPENED", size=15, box=MAP_WIDTH - 16,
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
    anchors = [project(story["lon"], story["lat"]) for story in local]
    labels = []
    offsets = [(0, 0)] + [
        (radius * math.cos(i * math.tau / 24), radius * math.sin(i * math.tau / 24))
        for radius in range(13, 84, 3)
        for i in range(24)
    ]
    for index, (ax, ay) in enumerate(anchors):
        for dx, dy in offsets:
            x, y = ax + dx, ay + dy
            if (LEFT + 11 <= x <= right - 11 and MAP_TOP + 11 <= y <= bottom - 11
                    and all(math.dist((x, y), other) >= 22 for other in labels)
                    and all(y > gy + 10 or x > gx + 130 or y < gy - 10 for gx, gy in global_pins)
                    and all(j == index or math.dist((x, y), other) >= 11
                            for j, other in enumerate(anchors))
                    and all(distance_to_segment(other, (ax, ay), (x, y)) >= 10 for other in labels)
                    and all(distance_to_segment((x, y), anchor, other) >= 10
                            for anchor, other in zip(anchors, labels))):
                labels.append((x, y))
                break
        else:
            raise ValueError(f"No room for map pin for story {local[index]['id']}")

    for story, (ax, ay), (x, y) in zip(local, anchors, labels):
        if (ax, ay) != (x, y):
            parts.append(f'<g id="leader-{story["id"]}">')
            parts.append(line(ax, ay, x, y, NAVY, .9))
            parts.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="1.5" fill="{NAVY}"/>')
            parts.append("</g>")
    for story, (x, y) in zip(local + global_stories, labels + global_pins):
        number = str(story["id"])
        parts.extend([
            f'<g id="pin-{number}">',
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="8.5" fill="{ACCENT}" stroke="{WHITE}" stroke-width="1.2"/>',
            text(round(x, 2), y + 4, number, size=SMALL_TYPE, box=16, bold=True, fill=WHITE, anchor="middle"),
            "</g>",
        ])
        if story["region"] == "Global":
            parts.append(text(x + 13, y + 4, "GLOBAL " + story["place"].upper(),
                              size=SMALL_TYPE, box=117, bold=True))
    counts = Counter(story["region"] for story in stories)
    value = " · ".join(f"{name} {counts[name]}" for name in REGIONS if counts[name])
    parts.append(text(LEFT, bottom + 13, value, size=SMALL_TYPE, box=MAP_WIDTH, fill=MUTED,
                      element_id="region-counts"))
    return "".join(parts)


def briefs_panel(stories):
    x = LEFT + MAP_WIDTH + 10
    parts = [rect(x, LOWER_TOP, RIGHT - x, 20, NAVY),
             text(x + 8, LOWER_TOP + 15, "ALSO ON SATURDAY 5 DECEMBER", size=15, box=RIGHT - x - 16,
                  bold=True, fill=WHITE)]
    row_height = (964 - (LOWER_TOP + 22)) / len(stories)
    for i, story in enumerate(stories):
        y = LOWER_TOP + 22 + (i + 0.8) * row_height
        label = kicker(story)
        source = story["source"]
        headline_x = x + width(label, BRIEF_TYPE, True) + 9
        source_x = RIGHT - width(source, BRIEF_TYPE)
        parts.extend([
            f'<g id="brief-{story["id"]}">',
            text(x, y, label, size=BRIEF_TYPE, box=RIGHT - x, bold=True, fill=ACCENT),
            text(headline_x, y, story["headline"], size=BRIEF_TYPE, box=source_x - headline_x - 9, bold=True,
                 element_id=f'headline-{story["id"]}'),
            text(RIGHT, y, source, size=BRIEF_TYPE, box=RIGHT - x, fill=MUTED, anchor="end"),
            line(x, y + 3, RIGHT, y + 3, thickness=.4) if i < len(stories) - 1 else "",
            "</g>",
        ])
    return "".join(parts)


def date_panel(data):
    items = [f'{item["text"]} ({item["true_date"]})' for item in data["excluded"]]
    excluded = " · ".join(items)
    parts = [
        line(LEFT, 966, RIGHT, 966),
        text(LEFT, 979, "DATE CHECK — NOT 5 DECEMBER",
             size=SMALL_TYPE, box=245, bold=True, element_id="date-check-heading"),
        text(LEFT, 992, excluded, size=SMALL_TYPE, box=RIGHT - LEFT, lines=2, step=12, element_id="date-check"),
        '<g id="status-legend">',
    ]
    x = LEFT + 245
    for status, label in (
        ("CONFIRMED", "(2+ outlets)"),
        ("OFFICIAL", "(government/agency)"),
        ("REPORTED", "(one outlet or local count)"),
        ("CLAIM", "(one side, unverified)"),
    ):
        fill, color = STATUSES[status]
        parts.append(chip(status, x, 968, fill, color, color if status == "CLAIM" else "none", compact=True))
        x += chip_width(status, compact=True) + 4
        parts.append(text(x, 979, label, size=SMALL_TYPE, box=RIGHT - x, fill=INK))
        x += width(label, SMALL_TYPE) + 12
    parts.extend([
        "</g>",
        rect(0, 1008, PAGE, 16, NAVY),
        text(LEFT, 1020, data["note"], size=12, box=RIGHT - LEFT, fill=WHITE, element_id="judge-note"),
    ])
    return "".join(parts)


def render(data, land):
    stories = data["stories"]
    leads, cards, briefs = (
        [story for story in stories if story["tier"] == tier]
        for tier in ("lead", "card", "brief")
    )
    if not (len(leads) == 3 and len(cards) == 12 and 12 <= len(briefs) <= 14
            and len(stories) == len(leads + cards + briefs)):
        raise ValueError("Layout requires 3 leads, 12 cards and 12–14 briefs.")
    regions = {story["region"] for story in stories} - {"Global"}
    counts = f"{len(stories)} STORIES · {len(regions)} REGIONS · ALL TIMES UTC"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(0, 0, PAGE, 98, NAVY),
        rect(0, 98, PAGE, 2, ACCENT),
        text(LEFT, 14, "THE WORLD IN ONE DAY", size=12, box=300, bold=True, fill=GOLD),
        text(RIGHT, 14, counts, size=SMALL_TYPE, box=420, bold=True, fill="#e2e9f4", anchor="end",
             element_id="masthead-counts"),
        text(LEFT - 2, 64, data["date"], size=71, box=RIGHT - LEFT, bold=True,
             serif=True, fill=WHITE, element_id="masthead-date"),
        text(LEFT, 92, " · ".join(data["deck"]) + " — all dated 5 Dec",
             size=18, box=RIGHT - LEFT, bold=True, fill=WHITE, element_id="masthead-deck"),
        numbers_panel(data["numbers"]),
        timeline_panel(data["timeline"]),
    ]
    for i, story in enumerate(leads):
        parts.append(story_panel(story, LEFT + 333 * i, 199, 326, lead=True))
    for i, story in enumerate(cards):
        row, col = divmod(i, 4)
        parts.append(story_panel(story, LEFT + 250 * col, 369 + 142 * row, 242))
    parts.extend([
        map_panel(leads + cards, stories, land),
        briefs_panel(briefs),
        date_panel(data),
        "</svg>",
    ])
    return "\n".join(parts) + "\n"


V5_LEFT = 24
V5_RIGHT = 1000
V5_PAPER = "#FAF7F0"
V5_INK = "#111827"
V5_ACCENT = "#991B1B"
V5_RULE = "#C8BDAD"
DIGEST_REGIONS = (
    "EUROPE", "MIDDLE EAST", "AFRICA", "AMERICAS",
    "ASIA-PACIFIC", "ECONOMY & TECH", "SCIENCE & HEALTH", "SPORT",
)
DIGEST_SLOTS = 4
V5_COLUMNS = (317, 329)


def v5_text(x, y, value, *, fill=V5_INK, **options):
    return text(x, y, value, fill=fill, **options)


def v5_stories(stories):
    leads, cards = [], []
    digest = {region: [] for region in DIGEST_REGIONS}
    for story in stories:
        tier = story["tier"]
        region = story.get("digest_region")
        if tier == "lead" and not region:
            leads.append(story)
        elif tier == "card" and not region:
            cards.append(story)
        elif tier in {"card", "brief", "digest"} and region in digest:
            box = digest[region]
            box.append(story)
            if len(box) > DIGEST_SLOTS:
                raise ValueError(f"Digest box {region} exceeds {DIGEST_SLOTS} items at story {story['id']}.")
        else:
            raise ValueError(f"Invalid v5 tier or digest_region for story {story['id']}: {tier}, {region!r}.")
    if len(leads) != 3 or len(cards) != 6:
        raise ValueError("v5 requires 3 leads and 6 medium cards.")
    return leads, cards, digest


def v5_masthead(data):
    span = V5_RIGHT - V5_LEFT
    counts = f"{len(data['stories'])} stories · {len(DIGEST_REGIONS)} regions · times UTC"
    deck = " · ".join(item["label"] for item in data["v5"]["deck"])
    return "".join([
        v5_text(V5_LEFT, 25, "WORLD NEWS · THE DAY IN FULL", size=13, box=span,
                bold=True, fill=V5_ACCENT, element_id="masthead-overline"),
        v5_text(V5_RIGHT, 25, counts, size=13, box=span, anchor="end", element_id="masthead-counts"),
        v5_text(V5_LEFT - 2, 82, data["date"], size=68, box=span, serif=True, bold=True,
                element_id="masthead-date"),
        v5_text(V5_LEFT, 110, deck, size=17, box=span, element_id="masthead-deck"),
        line(V5_LEFT, 119, V5_RIGHT, 119, V5_ACCENT, 1.5),
    ])


def v5_timeline(items):
    if len(items) != 6:
        raise ValueError("v5 needs six UTC events.")
    span = V5_RIGHT - V5_LEFT
    cell = span / len(items)
    parts = ['<g id="utc-bar">', rect(V5_LEFT, 124, span, 41, "#F1EBE0")]
    for index, item in enumerate(items):
        x = V5_LEFT + cell * index
        if index:
            parts.append(line(x, 131, x, 158, V5_RULE))
        parts.extend([
            f'<g id="timeline-{index + 1}">',
            v5_text(x + 7, 141, item["utc"], size=14, box=cell - 14, bold=True, fill=V5_ACCENT),
            v5_text(x + 7, 158, item["label"], size=14, box=cell - 14),
            "</g>",
        ])
    parts.append("</g>")
    return "".join(parts)


def v5_chip(label, x, y, w):
    size = 13.5
    return (rect(x, y, w, 20, "#F3E5DD", V5_ACCENT, 2)
            + v5_text(x + 7, y + 14.5, label, size=size, box=w - 14, bold=True, fill=V5_ACCENT))


def v5_story_copy(story, field):
    return story.get(f"v5_{field}", story[field])


def v5_lead(story, x, w):
    number = story["id"]
    status = story["status"]
    chip_w = 0
    chip_svg = ""
    if status in {"CLAIM", "REPORTED"}:
        chip_w = math.ceil(width(status, 13.5, True)) + 14
        chip_svg = v5_chip(status, x + w - chip_w, 320, chip_w)
        chip_w += 8
    return "".join([
        f'<g id="story-{number}">',
        illustration(story["scene"], x, 175, w, 139),
        v5_text(x, 336, kicker(story), size=14, box=w - chip_w, bold=True, fill=V5_ACCENT),
        chip_svg,
        v5_text(x, 365, f"{number:02}", size=24, box=34, bold=True, fill=V5_ACCENT,
                element_id=f"lead-number-{number}"),
        v5_text(x + 37, 365, v5_story_copy(story, "headline"), size=24, box=w - 37, lines=2, step=25,
                serif=True, bold=True, element_id=f"headline-{number}"),
        v5_text(x, 414, v5_story_copy(story, "fact"), size=14.5, box=w, lines=3, step=17.5,
                element_id=f"fact-{number}"),
        v5_text(x, 471, story["source"], size=13.5, box=w, fill="#374151", element_id=f"source-{number}"),
        "</g>",
    ])


def v5_card(story, x, y, w):
    number = story["id"]
    tx = x + 98
    status = story["status"]
    tag = status if status in {"CLAIM", "REPORTED"} else story.get("v5_tag")
    headline = v5_story_copy(story, "headline")
    multiline = "\n" in headline or width(headline, 16, True) > w - 102
    headline_y = y + (31 if multiline else 40)
    return "".join([
        f'<g id="story-{number}">',
        rect(x, y, w, 76, "#F5F0E6", V5_RULE),
        illustration(story["scene"], x + 7, y + 8, 83, 60),
        v5_text(tx, y + 14.5, tag, size=13.5, box=w - 102, bold=True, fill=V5_ACCENT) if tag else "",
        v5_text(tx, headline_y, headline, size=16, box=w - 102, lines=2, step=17,
                bold=True, element_id=f"headline-{number}"),
        v5_text(tx, y + 65, v5_story_copy(story, "fact"), size=13.5, box=w - 102,
                element_id=f"fact-{number}"),
        "</g>",
    ])


def v5_digest(digest):
    w, h = 235, 116
    parts = ['<g id="regional-digest">']
    for index, (region, stories) in enumerate(digest.items(), 1):
        row, column = divmod(index - 1, 4)
        x, y = V5_LEFT + column * 247, 666 + row * 126
        parts.extend([
            f'<g id="digest-region-{index}">',
            rect(x, y, w, h, V5_PAPER, V5_RULE),
            v5_text(x + 7, y + 21, region, size=15, box=w - 14, bold=True, fill=V5_ACCENT),
            line(x + 7, y + 28, x + w - 7, y + 28, V5_RULE),
        ])
        for slot, story in enumerate(stories):
            headline = story.get("digest_headline", story["headline"])
            try:
                parts.append(v5_text(x + 7, y + 46 + 20 * slot, headline, size=13.5, box=w - 14,
                                     element_id=f'headline-{story["id"]}'))
            except ValueError as error:
                raise ValueError(f"Digest box {region} overflows at story {story['id']}: {error}") from error
        parts.append("</g>")
    parts.append("</g>")
    return "".join(parts)


def render_v5(data):
    leads, cards, digest = v5_stories(data["stories"])
    span = V5_RIGHT - V5_LEFT
    w, pitch = V5_COLUMNS
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, V5_PAPER),
        v5_masthead(data),
        v5_timeline(data["v5"]["timeline"]),
    ]
    for index, story in enumerate(leads):
        x = V5_LEFT + index * pitch
        if index:
            parts.append(line(x - 6, 175, x - 6, 473, V5_RULE))
        parts.append(v5_lead(story, x, w))
    parts.append(line(V5_LEFT, 483, V5_RIGHT, 483, V5_RULE))
    for index, story in enumerate(cards):
        row, column = divmod(index, 3)
        parts.append(v5_card(story, V5_LEFT + column * pitch, 491 + row * 84, w))
    parts.extend([
        v5_digest(digest),
        '<g id="verification-key">',
        rect(V5_LEFT, 922, span, 84, "#ECEFF3"),
        v5_text(V5_LEFT + 12, 943, data["verification"], size=15.5, box=span - 64, lines=4, step=18,
                element_id="verification"),
        "</g>",
        "</svg>",
    ])
    return "\n".join(parts) + "\n"


def build(land_path=None, *, mode=None):
    mode = mode or ("v4" if land_path is not None else "v5")
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    if mode == "v5":
        page = render_v5(data)
    else:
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
    parser.add_argument("--mode", choices=("v4", "v5"), help="layout mode (default: v5, or v4 with --land)")
    parser.add_argument("--land", type=Path, help="land GeoJSON FeatureCollection for v4")
    args = parser.parse_args()
    if args.mode == "v4" and args.land is None:
        parser.error("--land is required in v4 mode")
    build(args.land, mode=args.mode)
