"""Build the newspaper SVG and rasterize it with librsvg."""

import argparse
import json
import math
import subprocess
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import east_asian_width

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PAGE = 1024
PAPER = "#fbf8ef"
INK = "#20201e"
MUTED = "#58534e"
RULE = "#b7afa0"
TINT = "#ede7db"
ACCENT = "#9c2d2b"
WHITE = "#fffdf8"

# Each scene uses a 120 by 72 drawing area and the page's three main colors.
SCENES = {
    "jet": """
        <path d="M0 48h120v24H0z" fill="#d9d4ca"/>
        <path d="M2 48h116M7 58h19m8 0h10m5 7h17m20 0h22" fill="none" stroke="#aaa091" stroke-width="1.6"/>
        <path d="M17 11l12 3 11 9 26 6 12 8-2 3-23-3-12 7-9-3 4-9-16-6-8 1-5-5 16-1z" fill="#20201e"/>
        <path d="M65 56h39l-7 9H73z" fill="#9c2d2b"/>
        <path d="M78 55v-8h15l5 8z" fill="#20201e"/>
        <path d="M82 49h9l2 4H82z" fill="#fffdf8"/>
        <path d="M80 46v-5m0 0h8" stroke="#20201e" stroke-width="2"/>
    """,
    "ship": """
        <path d="M7 48h108l-14 16H24zM26 34h22v12H26zm24 0h20v12H50zm22 0h17v12H72z
                 M27 23h20v9H27zm24 0h19v9H51z" fill="#20201e"/>
        <path d="M90 30h17v16H90zm5-12h4v12h-4z" fill="#9c2d2b"/>
        <path d="M9 67h26m8 0h24m11 0h29" stroke="#aaa091" stroke-width="2"/>
    """,
    "ballot": """
        <rect x="28" y="32" width="67" height="33" rx="3" fill="#9c2d2b"/>
        <path d="M34 32l6-11h43l8 11z" fill="#cda7a0"/>
        <path d="M49 30h27" stroke="#20201e" stroke-width="3"/>
        <path d="M49 9l30-6 4 20-30 6z" fill="#fffdf8" stroke="#20201e" stroke-width="2"/>
        <path d="M58 16l6 4 9-10" fill="none" stroke="#9c2d2b" stroke-width="3"/>
        <path d="M52 49h19" stroke="#fffdf8" stroke-width="2"/>
    """,
    "missile": """
        <path d="M12 66L61 27M29 67l34-29M62 65l18-23" stroke="#aaa091" stroke-width="2" stroke-dasharray="5 4"/>
        <path d="M59 39l10-18 18-9-5 19-18 14 1-8z" fill="#20201e"/>
        <path d="M90 16l9-12-2 14 14-3-11 9 12 8-15-2-2 13-6-13-11 4 7-10-8-7z" fill="#9c2d2b"/>
    """,
    "fire": """
        <path d="M18 21h28v42H18zm32-8h30v50H50zm34 20h17v30H84z" fill="#20201e"/>
        <path d="M24 29h5v7h-5zm11 0h5v7h-5zm-11 13h5v7h-5zm11 0h5v7h-5zm20-21h6v7h-6zm12 0h6v7h-6z" fill="#fffdf8"/>
        <path d="M74 66c-24-5-21-22-12-34 1 10 6 11 9 8 5-6 7-13 6-23 13 10 12 19 11 24 5 0 7-4 8-8 12 15 3 33-10 34z" fill="#9c2d2b"/>
        <path d="M77 65c-7-2-11-9-5-16 2 4 4 5 6 4l5-9c8 11 7 17 1 21z" fill="#f5d4c8"/>
    """,
    "drones_city": """
        <path d="M9 64V45h14V34h19v30h5V49h13v15h6V30h25v34h5V47h17v17z" fill="#20201e"/>
        <path d="M29 40h6m-6 8h6m37-11h5m5 0h5m-15 8h5m5 0h5m-15 8h5" stroke="#fffdf8" stroke-width="2"/>
        <path d="M27 12h18l-4 9h-9zM18 11h35M15 8h11m21 0h11M73 16h18l-4 7h-9zM69 15h26" fill="#9c2d2b" stroke="#9c2d2b" stroke-width="2"/>
        <path d="M102 11l9-8-4 12-7 6-4-4z" fill="#9c2d2b"/>
    """,
    "protest": """
        <path d="M18 8h33v21H18zm51 3h32v19H69z" fill="#9c2d2b"/>
        <path d="M34 29v21m48-20v20" stroke="#20201e" stroke-width="3"/>
        <path d="M23 17h22m29 2h20" stroke="#fffdf8" stroke-width="2"/>
        <circle cx="28" cy="44" r="7" fill="#20201e"/>
        <circle cx="58" cy="38" r="8" fill="#20201e"/>
        <circle cx="89" cy="44" r="7" fill="#20201e"/>
        <path d="M12 65q2-15 16-15 12 0 15 15zm26 0q2-19 20-19t20 19zm36 0q3-15 15-15 14 0 16 15z" fill="#20201e"/>
    """,
    "medicine": """
        <path d="M16 22h30v8H16zm3 10h24v30H19z" fill="#20201e"/>
        <path d="M20 40h22v14H20z" fill="#fffdf8"/>
        <path d="M28 44h6v2h3v3h-3v3h-6v-3h-3v-3h3z" fill="#9c2d2b"/>
        <g transform="translate(76 38) rotate(-35)" stroke="#20201e" stroke-width="2.5">
          <path d="M-29 0h12m34 0h16m-5-8v16M-17-8v16" fill="none"/>
          <rect x="-16" y="-7" width="33" height="14" fill="#fffdf8"/>
          <path d="M-14-4h19v8h-19z" fill="#9c2d2b" stroke="none"/>
        </g>
    """,
    "storm": """
        <path d="M21 41a10 10 0 0 1 3-20 17 17 0 0 1 29-10 19 19 0 0 1 33 8 12 12 0 1 1 7 22z" fill="#20201e"/>
        <path d="M57 37h14l-10 12h11L52 68l5-15H46z" fill="#9c2d2b"/>
        <path d="M32 47l-7 13m66-13l-7 13m21-13l-7 13" stroke="#aaa091" stroke-width="3"/>
    """,
    "court": """
        <path d="M13 25l47-18 47 18v5H13zm7 30h80v5H20zm-7 7h94v5H13z" fill="#20201e"/>
        <path d="M28 31h8v22h-8zm18 0h8v22h-8zm20 0h8v22h-8zm18 0h8v22h-8z" fill="#9c2d2b"/>
        <circle cx="60" cy="19" r="3" fill="#fffdf8"/>
    """,
    "rocket": """
        <path d="M60 4c-11 8-17 23-14 42h28c3-19-3-34-14-42zM47 29l-12 20h12zm26 0l12 20H73z" fill="#20201e"/>
        <circle cx="60" cy="25" r="6" fill="#fffdf8"/>
        <path d="M51 49h18l-9 19z" fill="#9c2d2b"/>
    """,
    "globe": """
        <circle cx="60" cy="36" r="30" fill="#fffdf8" stroke="#20201e" stroke-width="3"/>
        <ellipse cx="60" cy="36" rx="15" ry="30" fill="none" stroke="#20201e" stroke-width="2.5"/>
        <path d="M30 36h60M36 21h48M36 51h48" stroke="#20201e" stroke-width="2.5"/>
        <path d="M28 56q33 17 66-12" fill="none" stroke="#9c2d2b" stroke-width="5" stroke-linecap="round"/>
    """,
    "money": """
        <path d="M19 21h84v36H19z" fill="#20201e"/>
        <path d="M25 29q5 0 7-4h58q2 4 7 4v20q-5 0-7 4H32q-2-4-7-4z" fill="#fffdf8"/>
        <circle cx="61" cy="39" r="11" fill="#9c2d2b"/>
        <path d="M64 34h-4q-5 0-2 4l5 2q3 4-2 4h-4m4-13v16" fill="none" stroke="#fffdf8" stroke-width="1.5"/>
    """,
    "factory": """
        <path d="M14 63V39l22-14v14l23-14v14l25-14v38zm70 0l5-45h11l6 45z" fill="#20201e"/>
        <path d="M23 47h11v8H23zm20 0h11v8H43zm20 0h11v8H63z" fill="#fffdf8"/>
        <path d="M89 13h11" stroke="#9c2d2b" stroke-width="4"/>
    """,
    "flood": """
        <path d="M22 30L53 9l30 21zm10 1h42v23H32z" fill="#20201e"/>
        <path d="M47 36h12v16H47z" fill="#fffdf8"/>
        <path d="M9 52q9-8 18 0t18 0 18 0 18 0 18 0 13 0M9 63q9-8 18 0t18 0 18 0 18 0 18 0 13 0" fill="none" stroke="#9c2d2b" stroke-width="4"/>
    """,
    "quake": """
        <path d="M10 64V26h25v38zm33-1V12h26l-5 18 7 4-8 14 6 15zm30-1 9-31 24 10-5 21z" fill="#20201e"/>
        <path d="M17 34h5m3 0h5m18-14h8m-8 9h8m35 15h6" stroke="#fffdf8" stroke-width="2.5"/>
        <path d="M63 8l-3 23 9 4-9 13 8 17" fill="none" stroke="#9c2d2b" stroke-width="2.5"/>
    """,
    "football": """
        <circle cx="60" cy="36" r="28" fill="#fffdf8" stroke="#20201e" stroke-width="3"/>
        <path d="M60 26l11 8-4 12H53l-4-12zm-8-17 8 8 9-8zM33 29l9 6-4 12-6-1zm54 0-9 6 4 12 6-1z
                 M46 61l5-11 10 5 9-5 5 11z" fill="#20201e"/>
        <path d="M60 17v10m-18 8 8-1m21 0 8 1m-25 10-4 7m17-7 4 7" stroke="#20201e" stroke-width="2"/>
    """,
    "handshake": """
        <path d="M9 28l21-13 19 11-17 26-23-13zM111 28L90 15 73 26l16 26 22-13z" fill="#20201e"/>
        <path d="M30 43l15-18 13-3 12 5 17 18-5 8-8 1-5 7-11-4-5 4-18-12z" fill="#9c2d2b"/>
        <path d="M76 25l-16 1-10 10q4 6 12 0l5-4 15 15M61 43l13 11M55 49l14 11" fill="none" stroke="#fffdf8" stroke-width="2"/>
    """,
    "podium": """
        <circle cx="59" cy="19" r="10" fill="#20201e"/>
        <path d="M42 41q0-12 17-12 17 0 18 12z" fill="#20201e"/>
        <path d="M31 41h58l-6 24H37z" fill="#9c2d2b"/>
        <path d="M37 39l-6-10h-7m59 10 6-10h7" fill="none" stroke="#20201e" stroke-width="2.5"/>
        <path d="M52 50h16v7H52z" fill="#fffdf8"/>
    """,
    "plane": """
        <path d="M8 34l15 1 2-14h6l10 13 24-2-8-19h7l17 18 18-2q14 1 13 6-2 5-13 6l-22 1-14 16h-7l7-16-31 1-9-4-16-1z" fill="#20201e"/>
        <path d="M46 52l9 3-3 7-9-3zm28 5 9 3-3 7-9-3zm15-9 9 3-3 7-9-3z" fill="#9c2d2b"/>
    """,
    "train": """
        <path d="M13 22h66q16 0 28 21l4 8H13z" fill="#20201e"/>
        <path d="M21 29h14v10H21zm20 0h15v10H41zm21 0h15q9 0 15 10H62z" fill="#fffdf8"/>
        <path d="M13 44h91" stroke="#9c2d2b" stroke-width="3"/>
        <circle cx="26" cy="53" r="6" fill="#20201e"/><circle cx="89" cy="53" r="6" fill="#20201e"/>
        <path d="M10 62h103" stroke="#aaa091" stroke-width="2"/>
    """,
}


def width(text, size, bold=False):
    """Estimate FreeSans advance widths with a margin for bold and fallback glyphs."""
    narrow = " !'(),.:;Iijl|’"
    wide = "MWmw@%&—"
    units = sum(
        0.31 if char in narrow else 0.93 if char in wide else
        1.05 if east_asian_width(char) in "FW" else
        0.70 if char.isupper() else 0.57 if char.isascii() else 0.76
        for char in text
    )
    return units * size * (1.04 if bold else 1)


def text(x, y, value, *, size, box, lines=1, bold=False, fill=INK, element_id=None):
    """Wrap at word boundaries and reject text that cannot fit its allotted lines."""
    rows = []
    current = ""
    for word in value.split():
        if width(word, size, bold) > box:
            raise ValueError(f"Word too wide for {box}px at {size}px in {value!r}: {word!r}")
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
    weight = "bold" if bold else "normal"
    spans = "".join(
        f'<tspan x="{x}" y="{y + i * size * 1.05:.2f}">{escape(row)}</tspan>'
        for i, row in enumerate(rows)
    )
    return f'<text{element} font-size="{size}" font-weight="{weight}" fill="{fill}">{spans}</text>'


def rect(x, y, w, h, fill, stroke="none", radius=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def line(x1, y1, x2, y2, color=RULE, thickness=1):
    return f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" fill="none" stroke="{color}" stroke-width="{thickness}"/>'


def scene(name, x, y, w, h):
    return (
        rect(x, y, w, h, TINT) +
        f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 120 72">'
        f'{SCENES[name]}</svg>'
    )


def badge(value, x, y, size=10, fill=TINT, color=INK):
    w = math.ceil(width(value, size, True)) + 12
    return (
        rect(x, y, w, 15, fill, radius=2) +
        text(x + 6, y + 11, value, size=size, box=w - 12, bold=True, fill=color),
        w,
    )


def story_meta(story, x, y, w):
    color = ACCENT if story["status"] == "CLAIM" else INK
    status, status_w = badge(story["status"], x, y, size=8.5, fill=color, color=WHITE)
    region_x = x + status_w + 4
    region, region_w = badge(story["region"], region_x, y, size=8.5)
    source_x = region_x + region_w + 6
    source = text(source_x, y + 11, story["source"], size=9, box=x + w - source_x, fill=MUTED)
    return status + region + source


def story_panel(story, x, y, w, h, *, large=False, compact=False):
    panel = [f'<g id="story-{story["id"]}">', rect(x, y, w, h, WHITE, RULE)]
    if compact:
        panel.append(scene(story["scene"], x + 5, y + 5, 99, h - 10))
        tx = x + 113
        panel.append(text(tx, y + 21, story["headline"], size=17.5, box=x + w - tx - 6, lines=2, bold=True))
        panel.append(text(tx, y + 60, story["fact"], size=10.4, box=x + w - tx - 6, fill=MUTED))
        meta_y = y + 68
        marker = (x + 9, y + 9)
    else:
        panel.append(scene(story["scene"], x + 1, y + 1, w - 2, 99))
        tx = x + 11
        panel.append(text(tx, y + (130 if large else 126), story["headline"],
                          size=31 if large else 23, box=w - 22, lines=2, bold=True))
        panel.append(text(tx, y + 180, story["fact"], size=12.4 if large else 11.4, box=w - 22, fill=MUTED))
        meta_y = y + 189
        marker = (x + 10, y + 10)
    panel.append(story_meta(story, tx, meta_y, x + w - tx - 6))
    panel.append(badge(str(story["id"]), *marker, size=11, fill=ACCENT, color=WHITE)[0])
    panel.append("</g>")
    return "".join(panel)


def project(lon, lat):
    return 303 + lon * 1.49, 795 - lat * 1.05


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
                    if not points or math.dist(points[-1], (x, y)) >= 0.65:
                        points.append((x, y))
                if len(points) >= 3:
                    coordinates = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
                    paths.append(f"M{coordinates}Z")
            if paths:
                yield f'<path d="{" ".join(paths)}"/>'


def map_panel(stories, land):
    parts = [
        text(24, 690, "Where it happened", size=24, box=290, bold=True),
        text(313, 689, "Numbers match the illustrated stories", size=13, box=270, fill=MUTED),
        rect(24, 701, 558, 193, TINT, RULE),
    ]
    for lon in range(-120, 180, 60):
        x, _ = project(lon, 0)
        parts.append(line(x, 702, x, 893, "#d7cfc0"))
    for lat in range(-60, 90, 30):
        _, y = project(0, lat)
        parts.append(line(25, y, 581, y, "#d7cfc0"))
    parts.extend(['<g fill="#b7ad9c" fill-rule="evenodd">', *land_paths(land), "</g>"])

    anchors = [project(story["lon"], story["lat"]) for story in stories]
    labels = []
    for index, (ax, ay) in enumerate(anchors):
        offsets = [(0, 0)] + [
            (radius * math.cos(i * math.tau / 16), radius * math.sin(i * math.tau / 16))
            for radius in range(12, 73, 6)
            for i in range(16)
        ]
        for dx, dy in offsets:
            x, y = ax + dx, ay + dy
            if (36 <= x <= 570 and 713 <= y <= 882
                    and all(math.dist((x, y), other) >= 23 for other in labels)
                    and all(j == index or math.dist((x, y), other) >= 12
                            for j, other in enumerate(anchors))):
                labels.append((x, y))
                break
        else:
            raise ValueError(f"No room for map pin for story {stories[index]['id']}")

    for (ax, ay), (x, y) in zip(anchors, labels):
        if (ax, ay) != (x, y):
            parts.append(line(ax, ay, x, y, ACCENT, 1.2))
            parts.append(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="2" fill="{ACCENT}"/>')
    for story, (x, y) in zip(stories, labels):
        number = str(story["id"])
        number_w = width(number, 11.5, True)
        parts.extend([
            f'<g id="pin-{number}">',
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="9.7" fill="{ACCENT}" stroke="{WHITE}" stroke-width="1.3"/>',
            text(round(x - number_w / 2, 2), y + 4, number, size=11.5, box=18, bold=True, fill=WHITE),
            "</g>",
        ])
    return "".join(parts)


def briefs_panel(stories):
    parts = [text(603, 690, "Also on 5 Dec", size=24, box=397, bold=True)]
    for i, story in enumerate(stories):
        y = 702 + i * (192 / len(stories))
        parts.append(line(603, y, 1000, y))
        tx = 603
        if story["status"] == "CLAIM":
            label, label_w = badge("CLAIM", tx, y + 3, fill=ACCENT, color=WHITE)
            parts.append(label)
            tx += label_w + 6
        region_w = width(story["region"], 11)
        parts.append(text(tx, y + 14, story["headline"], size=14,
                          box=1000 - tx - region_w - 12, bold=True))
        parts.append(text(round(1000 - region_w, 2), y + 14, story["region"],
                          size=11, box=97, fill=MUTED))
    return "".join(parts)


def date_panel(data):
    parts = [
        rect(24, 905, 976, 76, TINT, RULE),
        text(36, 929, "Date check", size=20, box=137, bold=True),
        text(185, 929, "Only events that happened or were first reported on Sat 5 Dec 2026, any time zone",
             size=15, box=800),
        line(36, 939, 988, 939),
        text(36, 959, "Not 5 Dec — excluded", size=12, box=150, bold=True, fill=ACCENT),
    ]
    excluded = "  •  ".join(f'{item["true_date"]} · {item["text"]}' for item in data["excluded"])
    parts.append(text(185, 959, excluded, size=13, box=800, lines=2))
    parts.append(text(24, 1004, data["note"], size=12, box=976, fill=MUTED))
    return "".join(parts)


def render(data, land):
    stories = data["stories"]
    lead, second, cards, briefs = (
        [story for story in stories if story["tier"] == tier]
        for tier in ("lead", "second", "card", "brief")
    )
    if not (len(lead) == 1 and len(second) == 2 and len(cards) == 9 and 8 <= len(briefs) <= 12
            and len(stories) == len(lead + second + cards + briefs)):
        raise ValueError("Layout requires 1 lead, 2 secondary, 9 cards, and 8–12 briefs.")
    regions = {story["region"] for story in stories}
    subtitle = f"The world's news in one day — {len(stories)} stories, {len(regions)} regions"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE}" height="{PAGE}" '
        f'viewBox="0 0 {PAGE} {PAGE}" font-family="FreeSans">',
        rect(0, 0, PAGE, PAGE, PAPER),
        rect(24, 22, 976, 4, ACCENT),
        text(24, 83, data["date"].upper(), size=59, box=976, bold=True, element_id="masthead-date"),
        text(25, 111, subtitle, size=20, box=660, element_id="masthead-counts"),
        line(24, 125, 1000, 125, INK, 2),
    ]
    if data.get("placeholder"):
        parts.append(text(733, 111, "LAYOUT PROOF · PLACEHOLDER STORIES", size=11,
                          box=267, bold=True, fill=ACCENT))
    parts.append(story_panel(lead[0], 24, 138, 420, 211, large=True))
    for i, story in enumerate(second):
        parts.append(story_panel(story, 458 + i * 278, 138, 264, 211))
    for i, story in enumerate(cards):
        row, col = divmod(i, 3)
        parts.append(story_panel(story, 24 + 330 * col, 360 + 102 * row, 316, 91, compact=True))
    parts.extend([line(24, 665, 1000, 665, INK, 2), map_panel(lead + second + cards, land),
                  briefs_panel(briefs), date_panel(data), "</svg>"])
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
