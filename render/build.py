"""Build the newspaper SVG and rasterize it with librsvg."""

import argparse
import json
import math
import subprocess
from collections import Counter
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from scenes import DEFS, illustration

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PAGE = 1024
LEFT = 16
RIGHT = 1008
PAPER = "#f7f2e7"
INK = "#242528"
MUTED = "#514b43"
RULE = "#c8bcaa"
TINT = "#efe6d5"
ACCENT = "#953333"
WHITE = "#fffaf0"
REGIONS = ("Europe", "Africa", "Middle East", "Asia", "Americas", "Oceania")
STATUSES = {
    "CONFIRMED": ("#e1eadc", "#2e533c"),
    "OFFICIAL": ("#dce8ed", "#31526a"),
    "REPORTED": ("#f2e3c6", "#714710"),
    "CLAIM": (WHITE, ACCENT),
}


def width(value, size, bold=False):
    """Estimate font advances with headroom around wide letters."""
    units = sum(
        0.29 if char in " !'(),.:;Iijl|’‘“”" else
        0.84 if char in "MWmw@%&—" else
        0.65 if char.isupper() else 0.53 if char.isascii() else 0.64
        for char in value
    )
    return units * size * (1.06 if bold else 1)


def text(x, y, value, *, size, box, lines=1, step=None, bold=False, serif=False,
         italic=False, fill=INK, element_id=None, anchor="start"):
    """Wrap at word boundaries and reject text outside its allotted space."""
    if size < 11:
        raise ValueError(f"Type below the 11px minimum: {value!r}")
    rows = []
    current = ""
    for word in value.split():
        if width(word, size, bold) > box:
            raise ValueError(f"Word too wide for {box}px at {size}px: {word!r}")
        candidate = f"{current} {word}".strip()
        if current and width(candidate, size, bold) > box:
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


def chip(value, x, y, fill, color, stroke="none"):
    size = 11
    w = math.ceil(width(value, size, True)) + 10
    return (
        rect(x, y, w, 15, fill, stroke, 1.5) +
        text(x + w / 2, y + 11, value, size=size, box=w - 10, bold=True,
             fill=color, anchor="middle")
    )


def status_width(status):
    return math.ceil(width(status, 11, True)) + 10


def kicker(story):
    return f'{story["place"]} · {story["field"]}'.upper()


def story_panel(story, x, y, w, *, lead=False):
    h = 213 if lead else 135
    scene_h = 90 if lead else 42
    tx = x + 7
    body_w = w - 14
    parts = [
        f'<g id="story-{story["id"]}">',
        rect(x, y, w, h, WHITE, RULE),
        illustration(story["scene"], x + 1, y + 1, w - 2, scene_h),
        chip(str(story["id"]), x + 7, y + 7, INK, WHITE),
        text(tx, y + scene_h + 16, kicker(story),
             size=11, box=body_w, bold=True, fill=ACCENT),
        text(tx, y + scene_h + (41 if lead else 35), story["headline"],
             size=25 if lead else 18, box=body_w, lines=2,
             step=23 if lead else 17, bold=True, serif=True, element_id=f'headline-{story["id"]}'),
    ]
    if lead:
        tag = story["tag"]
        parts.append(chip(tag, x + w - 7 - status_width(tag), y + 7, ACCENT, WHITE))
        fact = " ".join(story["fact"])
        parts.append(text(tx, y + 170, fact, size=12, box=body_w, lines=3, step=13, fill=MUTED))
    else:
        parts.append(text(tx, y + 105, story["fact"], size=11, box=body_w, lines=2, step=11, fill=MUTED))
    status = story["status"]
    fill, color = STATUSES[status]
    chip_x = x + w - 6 - status_width(status)
    parts.extend([
        text(tx, y + h - 4, story["source"], size=11, box=chip_x - tx - 3, fill=MUTED),
        chip(status, chip_x, y + h - 15, fill, color, color if status == "CLAIM" else "none"),
        "</g>",
    ])
    return "".join(parts)


def timeline_panel(timeline):
    start = LEFT + 111
    spacing = (RIGHT - start) / len(timeline)
    parts = [rect(LEFT, 102, RIGHT - LEFT, 30, TINT),
             text(LEFT + 6, 121, "THE DAY IN UTC", size=11, box=103, bold=True, fill=ACCENT)]
    for i, item in enumerate(timeline):
        x = start + i * spacing
        parts.extend([
            line(x, 107, x, 127),
            text(x + 7, 115, item["utc"], size=11, box=spacing - 12, bold=True),
            text(x + 7, 127, item["label"], size=11, box=spacing - 12),
        ])
    return "".join(parts)


def numbers_panel(numbers):
    spacing = (RIGHT - LEFT) / len(numbers)
    parts = [text(LEFT, 148, "SATURDAY IN NUMBERS", size=11, box=175, bold=True, fill=ACCENT)]
    for i, stat in enumerate(numbers):
        x = LEFT + i * spacing
        figure = stat["display"]
        number_x = x + 8 + width(figure, 27, True) + 3
        parts.extend([
            rect(x + 1, 154, spacing - 5, 58, TINT),
            line(x + 1, 154, x + spacing - 4, 154, ACCENT, 1.5),
            text(x + 8, 177, figure, size=27, box=spacing - 33, bold=True, serif=True),
            text(number_x, 164, str(stat["story_id"]), size=11,
                 box=x + spacing - 6 - number_x, bold=True, fill=ACCENT),
            text(x + 8, 194, stat["caption"][0], size=11, box=spacing - 16),
            text(x + 8, 205, stat["caption"][1], size=11, box=spacing - 16),
        ])
    return "".join(parts)


def project(lon, lat):
    return 168 + lon * .82, 839 - lat * .86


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


def map_panel(illustrated, stories, land):
    parts = [
        text(LEFT, 745, "WHERE IT HAPPENED", size=17, box=285, bold=True, serif=True),
        rect(LEFT, 754, 304, 167, "#e4e9e3", RULE),
    ]
    for lon in range(-120, 180, 60):
        x, _ = project(lon, 0)
        parts.append(line(x, 755, x, 920, "#c7d0c8"))
    for lat in range(-60, 90, 30):
        _, y = project(0, lat)
        parts.append(line(17, y, 319, y, "#c7d0c8"))
    parts.extend(['<g fill="#b9b698" fill-rule="evenodd">', *land_paths(land), "</g>"])

    anchors = [project(story["lon"], story["lat"]) for story in illustrated]
    labels = []
    offsets = [(0, 0)] + [
        (radius * math.cos(i * math.tau / 16), radius * math.sin(i * math.tau / 16))
        for radius in range(11, 65, 4)
        for i in range(16)
    ]
    for index, (ax, ay) in enumerate(anchors):
        for dx, dy in offsets:
            x, y = ax + dx, ay + dy
            if (26 <= x <= 310 and 765 <= y <= 910
                    and all(math.dist((x, y), other) >= 18 for other in labels)
                    and all(j == index or math.dist((x, y), other) >= 9
                            for j, other in enumerate(anchors))):
                labels.append((x, y))
                break
        else:
            raise ValueError(f"No room for map pin for story {illustrated[index]['id']}")

    for (ax, ay), (x, y) in zip(anchors, labels):
        if (ax, ay) != (x, y):
            parts.append(line(ax, ay, x, y, ACCENT, 1))
            parts.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="1.7" fill="{ACCENT}"/>')
    for story, (x, y) in zip(illustrated, labels):
        number = str(story["id"])
        parts.extend([
            f'<g id="pin-{number}">',
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="8" fill="{ACCENT}" stroke="{WHITE}" stroke-width="1"/>',
            text(round(x, 2), y + 3.8, number, size=11, box=16, bold=True, fill=WHITE, anchor="middle"),
            "</g>",
        ])
    counts = Counter(story["region"] for story in stories)
    for i, group in enumerate((REGIONS[:3], REGIONS[3:])):
        value = " · ".join(f"{name} {counts[name]}" for name in group if counts[name])
        parts.append(text(LEFT, 932 + i * 11, value, size=11, box=304, fill=MUTED))
    return "".join(parts)


def briefs_panel(stories, linked):
    x = 332
    parts = [text(x, 745, "ALSO ON SATURDAY 5 DECEMBER", size=17, box=500, bold=True, serif=True)]
    rows = math.ceil(len(stories) / 2)
    row_height = 196 / rows
    for i, story in enumerate(stories):
        col, row = divmod(i, rows)
        tx = x + col * 344
        y = 750 + row * row_height
        label = kicker(story)
        if story["id"] in linked:
            label = f'{story["id"]} · {label}'
        status = story["status"]
        fill, color = STATUSES[status]
        chip_x = tx + 332 - status_width(status)
        source_x = chip_x - 6
        source_box = source_x - tx - width(label, 11, True) - 6
        parts.extend([
            f'<g id="brief-{story["id"]}">',
            line(tx, y, tx + 332, y),
            text(tx, y + 10, label, size=11, box=172, bold=True, fill=ACCENT),
            text(source_x, y + 10, story["source"], size=11, box=source_box, fill=MUTED, anchor="end"),
            chip(status, chip_x, y + 1, fill, color, color if status == "CLAIM" else "none"),
            text(tx, y + 21, story["headline"], size=13, box=332, bold=True, serif=True,
                 element_id=f'headline-{story["id"]}'),
            text(tx, y + 31, story["fact"], size=11, box=332, fill=MUTED),
            "</g>",
        ])
    return "".join(parts)


def date_panel(data):
    excluded = " · ".join(f'{item["text"]} ({item["true_date"]})' for item in data["excluded"])
    parts = [
        rect(LEFT, 947, RIGHT - LEFT, 75, TINT),
        line(LEFT, 947, RIGHT, 947, INK, 1.2),
        text(LEFT + 6, 959, "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:",
             size=11, box=304, bold=True, fill=ACCENT),
        text(LEFT + 6, 971, excluded, size=11, box=RIGHT - LEFT - 12, lines=2, step=11, fill=INK),
    ]
    x = LEFT + 6
    for status, label in (
        ("CONFIRMED", "(2+ outlets)"),
        ("OFFICIAL", "(government/agency)"),
        ("REPORTED", "(one outlet or local count)"),
        ("CLAIM", "(one side, unverified)"),
    ):
        fill, color = STATUSES[status]
        parts.append(chip(status, x, 985, fill, color, color if status == "CLAIM" else "none"))
        x += status_width(status) + 4
        parts.append(text(x, 996, label, size=11, box=148, fill=MUTED))
        x += width(label, 11) + 15
    parts.append(text(LEFT + 6, 1008, data["note"], size=11, box=RIGHT - LEFT - 12,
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
    counts = f"{len(stories)} stories · {len(regions)} regions · all times UTC"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        f"<defs>{DEFS}</defs>",
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(LEFT, 13, RIGHT - LEFT, 4, ACCENT),
        text(LEFT, 72, data["date"].upper(), size=60, box=RIGHT - LEFT, bold=True,
             serif=True, element_id="masthead-date"),
        text(LEFT + 1, 93, " · ".join(data["deck"]) + " — all dated 5 Dec",
             size=15, box=710, bold=True),
        text(RIGHT, 93, counts, size=12, box=268, anchor="end", element_id="masthead-counts"),
        timeline_panel(data["timeline"]),
        numbers_panel(data["numbers"]),
    ]
    for i, story in enumerate(leads):
        parts.append(story_panel(story, LEFT + 333 * i, 219, 326, lead=True))
    for i, story in enumerate(cards):
        row, col = divmod(i, 5)
        parts.append(story_panel(story, LEFT + 200 * col, 439 + 140 * row, 192))
    parts.extend([
        line(LEFT, 720, RIGHT, 720, INK, 2),
        map_panel(leads + cards, stories, land),
        briefs_panel(briefs, {stat["story_id"] for stat in data["numbers"]}),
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
