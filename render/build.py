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
CARD_TYPE = 17
BRIEF_TYPE = 13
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
    h = 180 if lead else 131
    fact_lines = story.get("fact_lines", 3)
    scene_h = 55 if lead else 31 - (fact_lines - 3) * 11
    tx = x + 7
    body_w = w - 14
    number = str(story["id"])
    headline = story["headline"]
    if split := story.get("headline_break"):
        words = headline.split()
        headline = " ".join(words[:split]) + "\n" + " ".join(words[split:])
    parts = [
        f'<g id="story-{number}">',
        rect(x, y, w, h, WHITE, RULE),
        illustration(story["scene"], x + 1, y + 1, w - 2, scene_h),
        f'<circle cx="{x + 16}" cy="{y + 15}" r="9.5" fill="{NAVY}" stroke="{WHITE}"/>',
        text(x + 16, y + 19, number, size=SMALL_TYPE, box=17, bold=True, fill=WHITE, anchor="middle"),
        text(tx, y + scene_h + 14, kicker(story),
             size=12, box=body_w, bold=True, fill=ACCENT),
        text(tx, y + scene_h + (35 if lead else 31), headline,
             size=25 if lead else CARD_TYPE, box=body_w, lines=2,
             step=23 if lead else 17, bold=True, serif=True, element_id=f'headline-{number}'),
    ]
    if lead:
        tag = story["tag"]
        parts.append(chip(tag, x + w - 7 - chip_width(tag), y + 7, ACCENT, WHITE))
        parts.append(text(tx, y + 128, story["fact"], size=12, box=body_w, lines=4, step=12, fill=MUTED,
                          element_id=f"fact-{number}"))
    else:
        parts.append(text(tx, y + scene_h + 61, story["fact"], size=SMALL_TYPE, box=body_w,
                          lines=fact_lines, step=11.5, fill=MUTED, element_id=f"fact-{number}"))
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
    parts = [rect(LEFT, 153, RIGHT - LEFT, 31, TINT),
             text(LEFT + 8, 172, "THE DAY IN UTC", size=SMALL_TYPE, box=98, bold=True, fill=ACCENT)]
    x = start
    for item, box in zip(timeline, widths):
        parts.extend([
            line(x, 158, x, 179),
            text(x + 7, 166, item["utc"], size=SMALL_TYPE, box=box, bold=True),
            text(x + 7, 179, item["label"], size=SMALL_TYPE, box=box),
        ])
        x += box + spacing
    return "".join(parts)


def numbers_panel(numbers):
    spacing = (RIGHT - LEFT) / len(numbers)
    parts = [text(LEFT, 96, "SATURDAY IN NUMBERS", size=SMALL_TYPE, box=175, bold=True, fill=ACCENT),
             line(LEFT, 99, RIGHT, 99)]
    for i, stat in enumerate(numbers):
        x = LEFT + i * spacing
        inset = 0 if i == 0 else 11
        figure = stat["display"]
        number_x = x + inset + width(figure, 28, True, True) + 4
        if i:
            parts.append(line(x, 103, x, 147))
        parts.extend([
            text(x + inset, 122, figure, size=28, box=spacing - inset - 14,
                 bold=True, serif=True, element_id=f"figure-{i + 1}"),
            text(number_x, 110, str(stat["story_id"]), size=SMALL_TYPE,
                 box=x + spacing - 6 - number_x, bold=True, fill=ACCENT),
            text(x + inset, 135, stat["caption"][0], size=SMALL_TYPE, box=spacing - 16),
            text(x + inset, 147, stat["caption"][1], size=SMALL_TYPE, box=spacing - 16),
        ])
    return "".join(parts)


LOWER_TOP = 778
MAP_WIDTH = 459
MAP_TOP = LOWER_TOP + 23
MAP_HEIGHT = 137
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

    for (ax, ay), (x, y) in zip(anchors, labels):
        if (ax, ay) != (x, y):
            parts.append(line(ax, ay, x, y, NAVY, .9))
            parts.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="1.5" fill="{NAVY}"/>')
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
    row_height = (951 - (LOWER_TOP + 22)) / len(stories)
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
        line(LEFT, 957, RIGHT, 957),
        text(LEFT, 971, "DATE CHECK — NOT 5 DECEMBER:",
             size=SMALL_TYPE, box=245, bold=True, fill=MUTED),
        text(LEFT, 984, excluded, size=SMALL_TYPE, box=RIGHT - LEFT, lines=2, step=12.5, fill=MUTED),
    ]
    x = LEFT + 245
    for status, label in (
        ("CONFIRMED", "(2+ outlets)"),
        ("OFFICIAL", "(government/agency)"),
        ("REPORTED", "(one outlet or local count)"),
        ("CLAIM", "(one side, unverified)"),
    ):
        fill, color = STATUSES[status]
        parts.append(chip(status, x, 960, fill, color, color if status == "CLAIM" else "none", compact=True))
        x += chip_width(status, compact=True) + 4
        parts.append(text(x, 971, label, size=SMALL_TYPE, box=RIGHT - x, fill=MUTED))
        x += width(label, SMALL_TYPE) + 12
    parts.append(text(LEFT, 1008, data["note"], size=SMALL_TYPE, box=RIGHT - LEFT,
                      lines=2, step=12, italic=True, fill=MUTED))
    return "".join(parts)


def render(data, land):
    stories = data["stories"]
    leads, cards, briefs = (
        [story for story in stories if story["tier"] == tier]
        for tier in ("lead", "card", "brief")
    )
    if not (len(leads) == 3 and len(cards) == 15 and 10 <= len(briefs) <= 12
            and len(stories) == len(leads + cards + briefs)):
        raise ValueError("Layout requires 3 leads, 15 cards and 10–12 briefs.")
    regions = {story["region"] for story in stories} - {"Global"}
    counts = f"{len(stories)} STORIES · {len(regions)} REGIONS · ALL TIMES UTC"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(0, 0, PAGE, 85, NAVY),
        rect(0, 85, PAGE, 2, ACCENT),
        text(LEFT, 14, "THE WORLD IN ONE DAY", size=12, box=300, bold=True, fill=GOLD),
        text(RIGHT, 14, counts, size=SMALL_TYPE, box=420, bold=True, fill="#e2e9f4", anchor="end",
             element_id="masthead-counts"),
        text(LEFT - 2, 69, data["date"], size=76, box=RIGHT - LEFT, bold=True,
             serif=True, fill=WHITE, element_id="masthead-date"),
        text(RIGHT, 96, " · ".join(data["deck"]) + " — all dated 5 Dec",
             size=SMALL_TYPE, box=RIGHT - LEFT - 185, bold=True, fill=MUTED, anchor="end"),
        numbers_panel(data["numbers"]),
        timeline_panel(data["timeline"]),
    ]
    for i, story in enumerate(leads):
        parts.append(story_panel(story, LEFT + 333 * i, 189, 326, lead=True))
    for i, story in enumerate(cards):
        row, col = divmod(i, 5)
        parts.append(story_panel(story, LEFT + 200 * col, 374 + 134 * row, 192))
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
