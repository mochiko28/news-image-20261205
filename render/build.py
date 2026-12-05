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
CARD_TYPE = 20.5
BADGE_TYPE = 18
LEAD_TOP = 199
LEAD_HEIGHT = 183
CARD_HEIGHTS = (158, 138, 124)
DATE_TOP = 988
PREVIEW = re.compile(r"\b(?:today|set\s+(?:for|to)|expected|scheduled|slated|to\s+hold)\b|\bwill(?=\s)",
                     re.IGNORECASE)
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
         italic=False, fill=INK, element_id=None, anchor="start", credit=False):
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


def story_panel(story, x, y, w, h):
    lead = story["tier"] == "lead"
    scene_h = 48 if lead else 39
    tx = x + 7
    body_w = w - 14
    number = str(story["id"])
    headline = story["headline"]
    if split := story.get("headline_break"):
        words = headline.split()
        headline = " ".join(words[:split]) + "\n" + " ".join(words[split:])
    headline_size = 25 if lead else CARD_TYPE
    headline_rows = wrap(headline, headline_size, body_w, bold=True, serif=True)
    headline_y = 79 if lead else 68
    headline_step = 21 if lead else 19
    fact_y = 113 if lead else headline_y + (len(headline_rows) - 1) * headline_step + 13
    fact_bottom = h - (32 if lead else 19)
    fact_step = 12.5
    fact_lines = 1 + int((fact_bottom - fact_y) / fact_step)
    badge = story["badge"]
    if not badge or badge not in story["fact"]:
        raise ValueError(f"Badge must appear verbatim in fact for story {number}: {badge!r}")
    badge_w = math.ceil(width(badge.upper(), BADGE_TYPE, True)) + 18
    badge_x = x + w - badge_w - 6
    if badge_x < x + 30:
        raise ValueError(f"Badge overlaps story number for story {number}: {badge!r}")
    parts = [
        f'<g id="story-{number}">',
        rect(x, y, w, h, WHITE, RULE),
        illustration(story["scene"], x + 1, y + 1, w - 2, scene_h),
        f'<circle cx="{x + 16}" cy="{y + 15}" r="10" fill="{NAVY}" stroke="{WHITE}"/>',
        text(x + 16, y + 19.5, number, size=SMALL_TYPE, box=18, bold=True, fill=WHITE, anchor="middle"),
        f'<g id="badge-{number}">',
        rect(badge_x, y + 5, badge_w, 25, NAVY, radius=12.5),
        text(badge_x + badge_w / 2, y + 23, badge.upper(), size=BADGE_TYPE, box=badge_w - 12,
             bold=True, fill=WHITE, anchor="middle"),
        "</g>",
        text(tx, y + scene_h + 13, kicker(story), size=SMALL_TYPE, box=body_w, bold=True, fill=ACCENT),
        text(tx, y + headline_y, headline,
             size=headline_size, box=body_w, lines=2, step=headline_step,
             bold=True, serif=True, element_id=f'headline-{number}'),
        text(tx, y + fact_y, story["fact"], size=SMALL_TYPE, box=body_w, lines=fact_lines, step=fact_step,
             fill=MUTED, element_id=f"fact-{number}"),
    ]
    if lead:
        parts.append(text(tx, y + h - 20, f'WHY IT MATTERS · {story["why_it_matters"]}', size=13.5,
                          box=body_w, bold=True, fill=ACCENT, element_id=f"why-it-matters-{number}"))
    status = story["status"]
    fill, color = STATUSES[status]
    chip_x = x + w - 6 - chip_width(status)
    parts.extend([
        text(tx, y + h - 4, story["source"], size=CREDIT_TYPE, box=chip_x - tx - 3,
             fill=MUTED, credit=True, element_id=f"source-{number}"),
        chip(status, chip_x, y + h - 17, fill, color, color if status == "CLAIM" else "none"),
        "</g>",
    ])
    return "".join(parts)


def timeline_panel(timeline):
    start = LEFT + 116
    widths = [max(width(item["utc"], SMALL_TYPE, True), width(item["label"], SMALL_TYPE))
              for item in timeline]
    spacing = (RIGHT - start - sum(widths)) / len(timeline)
    if spacing < 12:
        raise ValueError("Timeline entries overflow the page.")
    parts = [rect(LEFT, 166, RIGHT - LEFT, 30, TINT),
             text(LEFT + 8, 184, "THE DAY IN UTC", size=SMALL_TYPE, box=106, bold=True, fill=ACCENT)]
    x = start
    for index, (item, box) in enumerate(zip(timeline, widths), 1):
        parts.extend([
            f'<g id="timeline-{index}">',
            line(x, 170, x, 192),
            text(x + 7, 178, item["utc"], size=SMALL_TYPE, box=box, bold=True),
            text(x + 7, 192, item["label"], size=SMALL_TYPE, box=box),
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
                 box=spacing - 16, lines=2, step=12.5),
            "</g>",
            text(number_x, 125, str(stat["story_id"]), size=SMALL_TYPE,
                 box=x + spacing - 6 - number_x, bold=True, fill=ACCENT, element_id=f"number-ref-{i + 1}"),
        ])
    return "".join(parts)


LOWER_TOP = LEAD_TOP + LEAD_HEIGHT + 5 + sum(CARD_HEIGHTS) + 13
MAP_WIDTH = 360
MAP_TOP = LOWER_TOP + 23
MAP_HEIGHT = DATE_TOP - MAP_TOP - 29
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
                    and all(y > gy + 10 or x > gx + 146 or y < gy - 10 for gx, gy in global_pins)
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
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="9" fill="{ACCENT}" stroke="{WHITE}" stroke-width="1.2"/>',
            text(round(x, 2), y + 4, number, size=SMALL_TYPE, box=16, bold=True, fill=WHITE, anchor="middle"),
            "</g>",
        ])
        if story["region"] == "Global":
            parts.append(text(x + 13, y + 4, "GLOBAL " + story["place"].upper(),
                              size=SMALL_TYPE, box=124, bold=True))
    counts = Counter(story["region"] for story in stories)
    value = " · ".join(f"{name} {counts[name]}" for name in REGIONS if counts[name])
    parts.append(text(LEFT, bottom + 13, value, size=SMALL_TYPE, box=MAP_WIDTH, lines=2, step=13, fill=MUTED,
                      element_id="region-counts"))
    return "".join(parts)


def briefs_panel(stories):
    x = LEFT + MAP_WIDTH + 10
    gutter = 12
    column = (RIGHT - x - gutter) / 2
    first_y = LOWER_TOP + 33
    parts = ['<g id="briefs">', rect(x, LOWER_TOP, RIGHT - x, 20, NAVY),
             text(x + 8, LOWER_TOP + 15, "ALSO ON SATURDAY 5 DECEMBER", size=15, box=RIGHT - x - 16,
                  bold=True, fill=WHITE),
             line(x + column + gutter / 2, LOWER_TOP + 24, x + column + gutter / 2, DATE_TOP - 5)]
    layouts = []
    totals = [0]
    for story in stories:
        headline = wrap(story["headline"], SMALL_TYPE, column)
        fact = wrap(story.get("fact", ""), SMALL_TYPE, column)
        last = (fact or headline)[-1]
        source_row = len(headline) + len(fact) - 1
        if width(last, SMALL_TYPE) + 6 + width(story["source"], CREDIT_TYPE) > column:
            source_row += 1
        layouts.append((story, headline, fact, source_row))
        totals.append(totals[-1] + source_row + 1)

    # Balance line counts while preserving the reading order down each column.
    split = min(range(len(totals)), key=lambda i: abs(totals[-1] - 2 * totals[i]))
    tallest = max(totals[split], totals[-1] - totals[split])
    step = min(14.5, (DATE_TOP - 8 - first_y) / max(1, tallest - 1))
    if step < 13:
        raise ValueError(f"Briefs need {tallest} lines in one column, which exceeds the available space.")
    for index, items in enumerate((layouts[:split], layouts[split:])):
        cx = x + index * (column + gutter)
        y = first_y
        parts.append(f'<g id="brief-column-{index + 1}">')
        for story, headline, fact, source_row in items:
            number = story["id"]
            last_y = y + source_row * step
            parts.extend([
                f'<g id="brief-{number}">',
                text(cx, y, "\n".join(headline), size=SMALL_TYPE, box=column, lines=len(headline), step=step,
                     element_id=f"headline-{number}"),
                text(cx, y + len(headline) * step, "\n".join(fact), size=SMALL_TYPE, box=column,
                     lines=len(fact), step=step, fill=MUTED, element_id=f"fact-{number}") if fact else "",
                text(cx + column, last_y, story["source"], size=CREDIT_TYPE, box=column,
                     fill=MUTED, anchor="end", credit=True, element_id=f"source-{number}"),
                line(cx, last_y + 3, cx + column, last_y + 3, thickness=.45),
                "</g>",
            ])
            y = last_y + step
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
        text(LEFT, DATE_TOP + 30, copy, size=SMALL_TYPE, box=RIGHT - LEFT, element_id="date-check"),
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
    regions = {story["region"] for story in stories} - {"Global"}
    counts = f"{len(stories)} STORIES · {len(regions)} REGIONS · ALL TIMES UTC"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(0, 0, PAGE, 98, NAVY),
        rect(0, 98, PAGE, 2, ACCENT),
        text(LEFT, 14, "THE WORLD IN ONE DAY", size=SMALL_TYPE, box=300, bold=True, fill=GOLD),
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
        parts.append(story_panel(story, LEFT + 333 * i, LEAD_TOP, 326, LEAD_HEIGHT))
    for i, story in enumerate(cards):
        row, col = divmod(i, 4)
        y = LEAD_TOP + LEAD_HEIGHT + 5 + sum(CARD_HEIGHTS[:row]) + 4 * row
        parts.append(story_panel(story, LEFT + 250 * col, y, 242, CARD_HEIGHTS[row]))
    parts.extend([
        map_panel(leads + cards, stories, land),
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
