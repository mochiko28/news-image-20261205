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
REGIONS = ("Europe", "Africa", "Middle East", "Asia", "Americas", "Oceania")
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
    if size < 11:
        raise ValueError(f"Type below the 11px minimum: {value!r}")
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
    return math.ceil(width(value, 11, True)) + (6 if compact else 12)


def chip(value, x, y, fill, color, stroke="none", *, compact=False):
    w = chip_width(value, compact)
    return (
        rect(x, y, w, 13 if compact else 15, fill, stroke, 2) +
        text(x + w / 2, y + (10.5 if compact else 11.5), value, size=11, box=w - 6, bold=True,
             fill=color, anchor="middle")
    )


def kicker(story):
    return f'{story["place"]} · {story["field"]}'.upper()


def story_panel(story, x, y, w, *, lead=False):
    h = 220 if lead else 134
    scene_h = 88 if lead else 46
    tx = x + 8
    body_w = w - 16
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
        text(x + 16, y + 19, number, size=11, box=17, bold=True, fill=WHITE, anchor="middle"),
        text(tx, y + scene_h + 15, kicker(story),
             size=11, box=body_w, bold=True, fill=ACCENT),
        text(tx, y + (126 if lead else 78), headline,
             size=27 if lead else 19, box=body_w, lines=2,
             step=25 if lead else 17, bold=True, serif=True, element_id=f'headline-{number}'),
    ]
    if lead:
        tag = story["tag"]
        parts.append(chip(tag, x + w - 7 - chip_width(tag), y + 7, ACCENT, WHITE))
        fact = " ".join(story["fact"])
        parts.append(text(tx, y + 166, fact, size=12, box=body_w, lines=3, step=12, fill=MUTED))
        why = story.get("why")
        label = "WHY IT MATTERS:"
        label_width = width(label, 11, True) + 4
        if why and width(why, 11) <= body_w - label_width:
            parts.extend([
                line(tx, y + 194, tx + body_w, y + 194),
                text(tx, y + 204, label, size=11, box=label_width, bold=True),
                text(tx + label_width, y + 204, why, size=11, box=body_w - label_width, fill=MUTED),
            ])
    else:
        parts.append(text(tx, y + 107, story["fact"], size=11, box=body_w, lines=2, step=11, fill=MUTED))
    status = story["status"]
    fill, color = STATUSES[status]
    chip_x = x + w - 6 - chip_width(status, compact=True)
    parts.extend([
        text(tx, y + h - 3, story["source"], size=11, box=chip_x - tx - 3, fill=MUTED),
        chip(status, chip_x, y + h - 13.5, fill, color, color if status == "CLAIM" else "none", compact=True),
        "</g>",
    ])
    return "".join(parts)


def timeline_panel(timeline):
    start = LEFT + 111
    spacing = (RIGHT - start) / len(timeline)
    parts = [rect(LEFT, 193, RIGHT - LEFT, 30, TINT),
             text(LEFT + 8, 212, "THE DAY IN UTC", size=11, box=101, bold=True, fill=ACCENT)]
    for i, item in enumerate(timeline):
        x = start + i * spacing
        parts.extend([
            line(x, 198, x, 218),
            text(x + 8, 205, item["utc"], size=11, box=spacing - 13, bold=True),
            text(x + 8, 217, item["label"], size=11, box=spacing - 13),
        ])
    return "".join(parts)


def numbers_panel(numbers):
    spacing = (RIGHT - LEFT) / len(numbers)
    parts = [text(LEFT, 125, "SATURDAY IN NUMBERS", size=11, box=175, bold=True, fill=ACCENT),
             line(LEFT, 131, RIGHT, 131)]
    for i, stat in enumerate(numbers):
        x = LEFT + i * spacing
        inset = 0 if i == 0 else 11
        figure = stat["display"]
        number_x = x + inset + width(figure, 33, True, True) + 4
        if i:
            parts.append(line(x, 136, x, 185))
        parts.extend([
            text(x + inset, 158, figure, size=33, box=spacing - inset - 14,
                 bold=True, serif=True, element_id=f'figure-{stat["story_id"]}'),
            text(number_x, 145, str(stat["story_id"]), size=11,
                 box=x + spacing - 6 - number_x, bold=True, fill=ACCENT),
            text(x + inset, 173, stat["caption"][0], size=11, box=spacing - 16),
            text(x + inset, 185, stat["caption"][1], size=11, box=spacing - 16),
        ])
    return "".join(parts)


MAP_WIDTH = 352
MAP_TOP = 757
MAP_HEIGHT = 175
MAP_WEST, MAP_EAST = -110, 160
MAP_SOUTH, MAP_NORTH = -45, 65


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
        rect(LEFT, 733, MAP_WIDTH, 20, NAVY),
        text(LEFT + 8, 748, "WHERE IT HAPPENED", size=15, box=MAP_WIDTH - 16,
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

    anchors = [project(story["lon"], story["lat"]) for story in illustrated]
    labels = []
    offsets = [(0, 0)] + [
        (radius * math.cos(i * math.tau / 24), radius * math.sin(i * math.tau / 24))
        for radius in range(13, 65, 3)
        for i in range(24)
    ]
    for index, (ax, ay) in enumerate(anchors):
        for dx, dy in offsets:
            x, y = ax + dx, ay + dy
            if (LEFT + 11 <= x <= right - 11 and MAP_TOP + 11 <= y <= bottom - 11
                    and all(math.dist((x, y), other) >= 22 for other in labels)
                    and all(j == index or math.dist((x, y), other) >= 11
                            for j, other in enumerate(anchors))
                    and all(distance_to_segment(other, (ax, ay), (x, y)) >= 10 for other in labels)
                    and all(distance_to_segment((x, y), anchor, other) >= 10
                            for anchor, other in zip(anchors, labels))):
                labels.append((x, y))
                break
        else:
            raise ValueError(f"No room for map pin for story {illustrated[index]['id']}")

    for (ax, ay), (x, y) in zip(anchors, labels):
        if (ax, ay) != (x, y):
            parts.append(line(ax, ay, x, y, NAVY, .9))
            parts.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="1.5" fill="{NAVY}"/>')
    for story, (x, y) in zip(illustrated, labels):
        number = str(story["id"])
        parts.extend([
            f'<g id="pin-{number}">',
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="8.5" fill="{ACCENT}" stroke="{WHITE}" stroke-width="1.2"/>',
            text(round(x, 2), y + 3.8, number, size=11, box=16, bold=True, fill=WHITE, anchor="middle"),
            "</g>",
        ])
    counts = Counter(story["region"] for story in stories)
    value = " · ".join(f"{name} {counts[name]}" for name in REGIONS if counts[name])
    parts.append(text(LEFT, 944, value, size=11, box=MAP_WIDTH, fill=MUTED))
    return "".join(parts)


def briefs_panel(stories):
    x = LEFT + MAP_WIDTH + 10
    gutter = 12
    middle = (RIGHT - x - gutter) / 2
    first_width = middle - 12
    second_width = middle + 12
    parts = [rect(x, 733, RIGHT - x, 20, NAVY),
             text(x + 8, 748, "ALSO ON SATURDAY 5 DECEMBER", size=15, box=RIGHT - x - 16,
                  bold=True, fill=WHITE)]
    rows = math.ceil(len(stories) / 2)
    row_height = 204 / rows
    for i, story in enumerate(stories):
        col, row = divmod(i, rows)
        tx = x + col * (first_width + gutter)
        col_width = (first_width, second_width)[col]
        end = tx + col_width
        y = 755 + row * row_height
        label = kicker(story)
        status = story["status"]
        fill, color = STATUSES[status]
        chip_x = end - chip_width(status, compact=True)
        source_box = col_width - width(label, 11, True) - 8
        source_y = y + 8.5
        source = story["source"]
        time_label = ""
        if prefix := story.get("utc_prefix"):
            clock_x = end - width(source, 11) - 8
            time_label = text(clock_x, source_y, f'{prefix} {story["utc"]} UTC', size=11,
                              box=source_box - (end - clock_x), fill=MUTED, anchor="end")
        parts.extend([
            f'<g id="brief-{story["id"]}">',
            text(tx, y + 10, label, size=11, box=col_width, bold=True, fill=ACCENT),
            chip(status, chip_x, y + 9.5, fill, color, color if status == "CLAIM" else "none", compact=True),
            text(end, source_y, source, size=11, box=source_box, fill=MUTED, anchor="end"),
            time_label,
            text(tx, y + 20, story["headline"], size=13, box=chip_x - tx - 5, bold=True, serif=True,
                 element_id=f'headline-{story["id"]}'),
            text(tx, y + 31, story["fact"], size=11, box=col_width, fill=MUTED),
            line(tx, y + row_height + 1.6, end, y + row_height + 1.6, thickness=.4) if row < rows - 1 else "",
            "</g>",
        ])
    return "".join(parts)


def date_panel(data):
    items = [f'{item["text"]} ({item["true_date"]})' for item in data["excluded"]]
    midpoint = (len(items) + 1) // 2
    excluded = " · ".join(items[:midpoint]) + "\n" + " · ".join(items[midpoint:])
    parts = [
        line(LEFT, 960, RIGHT, 960),
        text(LEFT, 973.5, "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:",
             size=11, box=304, bold=True, fill=MUTED),
        text(LEFT, 985, excluded, size=11, box=RIGHT - LEFT, lines=2, step=11, fill=MUTED),
    ]
    x = LEFT + 304
    for status, label in (
        ("CONFIRMED", "(2+ outlets)"),
        ("OFFICIAL", "(government/agency)"),
        ("REPORTED", "(one outlet or local count)"),
        ("CLAIM", "(one side, unverified)"),
    ):
        fill, color = STATUSES[status]
        parts.append(chip(status, x, 963, fill, color, color if status == "CLAIM" else "none", compact=True))
        x += chip_width(status, compact=True) + 4
        parts.append(text(x, 973.5, label, size=11, box=RIGHT - x, fill=MUTED))
        x += width(label, 11) + 15
    parts.append(text(LEFT, 1009, data["note"], size=11, box=900,
                      lines=2, step=11, italic=True, fill=MUTED))
    return "".join(parts)


def render(data, land):
    stories = data["stories"]
    leads, cards, briefs = (
        [story for story in stories if story["tier"] == tier]
        for tier in ("lead", "card", "brief")
    )
    if not (len(leads) == 3 and len(cards) == 10 and 12 <= len(briefs) <= 14
            and len(stories) == len(leads + cards + briefs)):
        raise ValueError("Layout requires 3 leads, 10 cards and 12–14 briefs.")
    regions = {story["region"] for story in stories}
    counts = f"{len(stories)} STORIES · {len(regions)} REGIONS · ALL TIMES UTC"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(0, 0, PAGE, 108, NAVY),
        rect(0, 108, PAGE, 3, ACCENT),
        text(LEFT, 16, "THE WORLD IN ONE DAY", size=12, box=300, bold=True, fill=GOLD),
        text(RIGHT, 16, counts, size=11, box=420, bold=True, fill="#e2e9f4", anchor="end",
             element_id="masthead-counts"),
        text(LEFT - 2, 75, data["date"], size=76, box=RIGHT - LEFT, bold=True,
             serif=True, fill=WHITE, element_id="masthead-date"),
        text(LEFT, 103, " · ".join(data["deck"]) + " — all dated 5 Dec",
             size=15, box=RIGHT - LEFT, bold=True, fill="#e2e9f4"),
        numbers_panel(data["numbers"]),
        timeline_panel(data["timeline"]),
    ]
    for i, story in enumerate(leads):
        parts.append(story_panel(story, LEFT + 333 * i, 230, 326, lead=True))
    for i, story in enumerate(cards):
        row, col = divmod(i, 5)
        parts.append(story_panel(story, LEFT + 200 * col, 457 + 138 * row, 192))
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
