"""Validate the numbered front page and check byte-for-byte reproducibility."""

import argparse
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple
from xml.etree import ElementTree

from build import (
    BOTTOM_HEIGHT, BOTTOM_TOP, BRIEF_LEFT, DATE_CHECK_HEIGHT, DATE_CHECK_TOP, DEFAULT_LAND, FOOTER_BASELINE,
    KICKER, LEFT, LEGEND, MAP_WIDTH, MAX_BYTES, MIN_TYPE, NUMBER_HEIGHT, NUMBERS, NUMBERS_TOP, PAGE,
    PIN_RADIUS, PREVIEW, RIGHT, SMALL_TYPE, STATUSES, TIMELINE_HEIGHT, TIMELINE_TOP, brief_layout, card_layout,
    pin_position, text_metrics,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = {"svg": "http://www.w3.org/2000/svg"}
ISSUE_DATE = re.compile(r"\b(?:0?5\s+Dec(?:ember)?|Dec(?:ember)?\s+0?5)(?:,?\s+2026)?\b|\b2026-12-05\b",
                        re.IGNORECASE)
OFF_DATE_WORDING = re.compile(r"\bFri(?:day)?\b|\bsince\s+\d{1,2}\s+Dec(?:ember)?\b", re.IGNORECASE)
MONTH = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|"
         r"Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
DAY = r"\d{1,2}(?:\s*[-–—]\s*\d{1,2})?"
CALENDAR_DATE = re.compile(fr"\b(?:{DAY}\s+{MONTH}|{MONTH}\s+{DAY})(?:,?\s+\d{{4}})?\b"
                           r"|\b\d{4}-\d{2}-\d{2}\b", re.IGNORECASE)
EXCLUDED = ("Tunisia shipwreck", "Woolworths data breach", "Havana leaflets", "Fujian tunnel fire", "US F-16 crash")
EXCLUDED_WORDING = re.compile(r"Tunisia shipwreck|Woolworths|Havana leaflets|Fujian|\bF-16\b", re.IGNORECASE)
LEAD_IDS = (1, 4, 10)
CARD_IDS = (2, 3, 12, 8, 13, 72, 14, 11, 9, 15)
CONTINENTS = {"Africa", "Asia", "Europe", "North America", "Oceania", "South America"}
OUTPUTS = (ROOT / "entry.png", *(HERE / "out" / name for name in ("page.svg", "preview300.png", "preview512.png")))

sys.path.insert(0, str(ROOT))
from main import dimensions


class Bounds(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float

    @classmethod
    def from_rect(cls, node):
        x, y, w, h = (float(node.get(attr)) for attr in ("x", "y", "width", "height"))
        return cls(x, y, x + w, y + h)

    @classmethod
    def from_size(cls, x, y, width, height):
        return cls(x, y, x + width, y + height)

    def contains(self, other):
        return (self.left <= other.left <= other.right <= self.right
                and self.top <= other.top <= other.bottom <= self.bottom)

    def horizontal_gap(self, other):
        return max(self.left, other.left) - min(self.right, other.right)

    def vertical_gap(self, other):
        return max(self.top, other.top) - min(self.bottom, other.bottom)

    def overlaps(self, other):
        return self.horizontal_gap(other) < 0 and self.vertical_gap(other) < 0


def by_id(node, element_id):
    result = node.find(f".//*[@id='{element_id}']")
    assert result is not None, f"Missing SVG element {element_id}"
    return result


def visible_text(node):
    return " ".join(fragment.strip() for fragment in node.itertext() if fragment.strip())


def match_text(page, element_id, value):
    node = by_id(page, element_id)
    assert visible_text(node) == " ".join(value.split()), f"Wrong copy in {element_id}"
    return node


def text_boxes(panel):
    """Measure SVG ink at the rendered scale, including labels inside scene viewBoxes."""
    frames = {}
    for scene in panel.findall(".//svg:svg", SVG):
        x, y, w, h = (float(scene.get(attr)) for attr in ("x", "y", "width", "height"))
        vx, vy, vw, vh = map(float, scene.get("viewBox").split())
        sx, sy = w / vw, h / vh
        for label in scene.findall(".//svg:text", SVG):
            frames[label] = (x - vx * sx, y - vy * sy, sx, sy)
        assert scene.get("preserveAspectRatio") == "none"
    for label in panel.findall(".//svg:text", SVG):
        copy = visible_text(label)
        assert len(label) and not (label.text or "").strip() and label.get("transform") is None, (
            f"Unmeasured SVG text in {copy!r}"
        )
        ox, oy, sx, sy = frames.get(label, (0, 0, 1, 1))
        for span in label.findall("svg:tspan", SVG):
            copy = visible_text(span)
            x, y = float(span.get("x")), float(span.get("y"))
            size = float(span.get("font-size", label.get("font-size")))
            metrics = text_metrics(copy, size, bold=span.get("font-weight", label.get("font-weight")) == "bold",
                                   serif=label.get("font-family") == "FreeSerif")
            alignment = {"start": 0, "middle": .5, "end": 1}[label.get("text-anchor", "start")]
            x -= metrics.advance * alignment
            yield label, copy, Bounds(ox + (x + metrics.left) * sx, oy + (y + metrics.top) * sy,
                                      ox + (x + metrics.right) * sx, oy + (y + metrics.bottom) * sy), size * min(sx, sy)


def validate_text_spacing(boxes):
    canvas = Bounds(LEFT - 1, 12, RIGHT + 1, PAGE - 10)
    for _, copy, box, _ in boxes:
        assert canvas.contains(box), f"Text outside the page margins: {copy!r} at {box}"
    for (_, a, first, _), (_, b, second, _) in combinations(boxes, 2):
        if first.horizontal_gap(second) >= 0:
            continue
        gap = first.vertical_gap(second)
        assert gap >= 1, f"{a!r} and {b!r} have a {gap:.2f}px vertical gap (need 1px)"


def validate_data(data):
    stories = data["stories"]
    cards, briefs = stories[:13], stories[13:]
    assert data["date"] == "Saturday 5 December 2026"
    assert 4 <= len(data["deck"]) <= 5
    assert len({story["id"] for story in stories}) == len(stories)
    assert tuple(story["id"] for story in cards) == LEAD_IDS + CARD_IDS
    assert 22 <= len(briefs) <= 24
    assert [story["tier"] for story in stories] == ["lead"] * 3 + ["card"] * 10 + ["brief"] * len(briefs)
    assert {story["continent"] for story in stories if story["continent"]} == CONTINENTS
    assert [item["text"] for item in data["excluded"]] == list(EXCLUDED)
    assert all(item["true_date"] == "4 Dec" for item in data["excluded"])
    for story in stories:
        assert type(story["id"]) is int and story["id"] >= 1
        assert story["date"] == "2026-12-05" and story["status"] in STATUSES
        assert story["source"].strip()
    for story in cards:
        if story["continent"] is None:
            assert story["region"] == "Global" and "lat" not in story and "lon" not in story
        else:
            assert -90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180
        assert len(story["headline"].splitlines()) == 2
        assert len(story["deck"].splitlines()) == (3 if story["scene"] == "tanker" else 2)
        assert all(story[field].strip() for field in ("scene", "tag", "deck", "headline"))
    for story in cards[:3]:
        assert story["why_it_matters"].strip() and " · " in story["source"]

    timeline = data["timeline"]
    assert 6 <= len(timeline) <= 7
    starts = []
    for event in timeline:
        assert re.fullmatch(r"~?(?:[01]\d|2[0-3]):[0-5]\d(?:–(?:[01]\d|2[0-3]):[0-5]\d)?", event["utc"])
        assert event["label"].strip() and event["note"].endswith(".md")
        start, _, end = event["utc"].lstrip("~").partition("–")
        assert not end or end > start
        starts.append(start)
    assert starts == sorted(set(starts))

    indexed = {story["id"]: story for story in stories}
    for story_id, value, _, _ in NUMBERS:
        story = indexed[story_id]
        copy = " ".join(story.get(key, "") for key in ("headline", "tag", "fact"))
        if value == "1.1m":
            # The strip rounds the registration count to the nearest tenth of a million.
            registered = int(re.search(r"(\d[\d,]+) registered voters", copy)[1].replace(",", ""))
            assert f"{registered / 1_000_000:.1f}m" == value
        else:
            assert re.search(fr"(?<!\d){re.escape(value)}(?!\d)", copy), f"{value!r} missing in story {story_id}"


def validate_type_and_dates(page):
    exclusions = by_id(by_id(page, "date-check"), "date-check-exclusions")
    small = {by_id(page, "status-legend")}
    for group in page.findall(".//svg:g", SVG):
        if group.get("id", "").startswith("map-pin-"):
            small.add(group.find("svg:text", SVG))
    small.update(label for label in page.findall(".//svg:text", SVG)
                 if label.get("id", "").startswith(("brief-source-", "source-")))
    for label in page.findall(".//svg:text", SVG):
        copy = visible_text(label)
        assert not PREVIEW.search(copy), f"Preview wording in rendered text: {copy!r}"
        if label is not exclusions:
            assert not OFF_DATE_WORDING.search(copy) and not EXCLUDED_WORDING.search(copy) and all(
                ISSUE_DATE.fullmatch(date) for date in CALENDAR_DATE.findall(copy)
            ), f"Off-date wording in rendered text: {copy!r}"
    measured = list(text_boxes(page))
    for label, copy, _, size in measured:
        floor = SMALL_TYPE if label in small else MIN_TYPE
        assert size >= floor - .001, f"Type below {floor}px: {copy!r} at {size:.2f}px"
    validate_text_spacing(measured)
    return Counter(round(size, 2) for _, _, _, size in measured)


def assert_text_inside(panel, bounds):
    for _, copy, box, _ in text_boxes(panel):
        assert bounds.contains(box), f"{copy!r} runs outside {panel.get('id')} at {box}"


def circle(node):
    return tuple(float(node.get(key)) for key in ("cx", "cy", "r"))


def validate_cards(page, stories):
    panels = []
    for number, story, layout, scene_height in card_layout(stories):
        panel = by_id(page, f"story-{number}")
        assert panel.get("data-story") == str(story["id"])
        bounds = Bounds.from_size(*layout)
        assert Bounds.from_rect(panel.find("svg:rect", SVG)) == bounds
        assert_text_inside(panel, bounds)
        panels.append(bounds)
        scene = panel.find("svg:svg", SVG)
        assert scene.get("id") == f'scene-{story["scene"]}'
        scene_bounds = Bounds.from_rect(scene)
        assert scene_bounds == Bounds.from_size(*layout[:3], scene_height)
        for _, copy, box, _ in text_boxes(panel):
            if copy in {"DOHA FORUM", "BURUNDI"}:
                assert scene_bounds.contains(box), f"Artwork label clipped: {copy}"
        index = match_text(panel, f"card-number-{number}", str(number))
        cx, cy, radius = circle(index.find("svg:circle", SVG))
        marker_bounds = Bounds(cx - radius, cy - radius, cx + radius, cy + radius)
        tag = match_text(panel, f"tag-{number}", story["tag"])
        tag_bounds = Bounds.from_rect(tag.find("svg:rect", SVG))
        assert scene_bounds.contains(marker_bounds) and scene_bounds.contains(tag_bounds)
        assert marker_bounds.horizontal_gap(tag_bounds) >= 3, f"Tag crowds number {number}"
        assert_text_inside(index, marker_bounds)
        assert_text_inside(tag, tag_bounds)

        headline = match_text(panel, f"headline-{number}", story["headline"])
        deck = match_text(panel, f"deck-{number}", story["deck"])
        assert len(headline) == 2 and headline.get("font-family") == "FreeSerif"
        assert len(deck) == len(story["deck"].splitlines())
        match_text(panel, f"region-{number}", f'{story["place"]} · {story["field"]}'.upper())
        source = match_text(panel, f"source-{number}", f'5 Dec · {story.get("footer_source", story["source"])}')
        status = match_text(panel, f"status-{number}", story["status"])
        status_bounds = Bounds.from_rect(status.find("svg:rect", SVG))
        assert_text_inside(status, status_bounds)
        source_box = next(box for label, _, box, _ in text_boxes(panel) if label is source)
        assert source_box.horizontal_gap(status_bounds) >= 1
        if number <= 3:
            match_text(panel, f"why-label-{number}", "WHY IT MATTERS")
            match_text(panel, f"why-{number}", story["why_it_matters"])
    assert all(not first.overlaps(second) for first, second in combinations(panels, 2))
    return panels


def validate_map_and_briefs(page, cards, briefs):
    world = by_id(page, "world-map")
    map_bounds = Bounds.from_size(LEFT, BOTTOM_TOP, MAP_WIDTH, BOTTOM_HEIGHT)
    assert Bounds.from_rect(world.find("svg:rect", SVG)) == map_bounds
    assert_text_inside(world, map_bounds)
    match_text(world, "map-heading", "WHERE IT HAPPENED · PINS 1–13")
    assert len(by_id(world, "map-land").findall("svg:path", SVG)) > 100
    pins = []
    for number, story in enumerate(cards, 1):
        group = match_text(world, f"map-pin-{number}", str(number))
        cx, cy, radius = circle(group.find("svg:circle", SVG))
        assert radius == PIN_RADIUS
        assert map_bounds.contains(Bounds(cx - radius, cy - radius, cx + radius, cy + radius))
        anchor, center = pin_position(number, story)
        assert (cx, cy) == center
        if anchor and anchor != center:
            ax, ay, _ = circle(by_id(world, f"map-anchor-{number}"))
            assert (ax, ay) == anchor
        if anchor is None:
            match_text(world, "map-global-label", "GLOBAL MARKETS")
        pins.append((cx, cy))
    assert all(math.dist(a, b) >= 2 * PIN_RADIUS + 1 for a, b in combinations(pins, 2)), "Map pins overlap"

    panel = by_id(page, "briefs")
    brief_bounds = Bounds(BRIEF_LEFT, BOTTOM_TOP, RIGHT, BOTTOM_TOP + BOTTOM_HEIGHT)
    assert Bounds.from_rect(panel.find("svg:rect", SVG)) == brief_bounds
    assert_text_inside(panel, brief_bounds)
    match_text(panel, "briefs-heading", f"ALSO ON SATURDAY 5 DECEMBER — {len(briefs)} MORE")
    for number, story, x, y, width in brief_layout(briefs):
        item = by_id(panel, f"brief-{number}")
        assert item.get("data-story") == str(story["id"])
        match_text(item, f"brief-region-{number}", f'{number} {story["label"]}')
        match_text(item, f"brief-fact-{number}", story["brief"])
        if source := story.get("brief_source"):
            match_text(item, f"brief-source-{number}", source)
        assert_text_inside(item, Bounds(x - 1, y - 11, x + width + 1, y + 5))
        assert all(len(label) == 1 for label in item.findall("svg:text", SVG))
        assert all(float(by_id(item, f"brief-{part}-{number}").get("font-size")) >= 13
                   for part in ("region", "fact"))
    return map_bounds, brief_bounds


def validate_issue_layout(page, data):
    stories = data["stories"]
    assert float(page.get("width")) == float(page.get("height")) == PAGE
    masthead = by_id(page, "masthead")
    match_text(masthead, "masthead-kicker", KICKER)
    title = match_text(masthead, "masthead-date", data["date"])
    assert 46 <= float(title.get("font-size")) <= 52 and title.get("font-family") == "FreeSerif"
    match_text(masthead, "masthead-deck", " · ".join(data["deck"]))
    assert_text_inside(masthead, Bounds(LEFT, 12, RIGHT, 103))
    badge = by_id(masthead, "masthead-badge")
    match_text(badge, "masthead-counts", f"{len(stories)} STORIES · {len(CONTINENTS)} CONTINENTS")
    assert visible_text(badge).endswith("ALL FROM 5 DEC 2026")
    badge_bounds = Bounds.from_rect(badge.find("svg:rect", SVG))
    assert_text_inside(badge, badge_bounds)
    deck = by_id(masthead, "masthead-deck")
    assert all(not box.overlaps(badge_bounds) for label, _, box, _ in text_boxes(masthead) if label is deck)

    numbers = by_id(page, "saturday-numbers")
    number_bounds = Bounds(LEFT, NUMBERS_TOP, RIGHT, NUMBERS_TOP + NUMBER_HEIGHT)
    assert Bounds.from_rect(numbers.find("svg:rect", SVG)) == number_bounds
    tiles = numbers.findall("svg:g", SVG)
    assert len(tiles) == len(NUMBERS) == 6
    cell = (RIGHT - LEFT) / 6
    for index, (tile, (_, figure, caption, _)) in enumerate(zip(tiles, NUMBERS, strict=True)):
        number, label = tile.findall("svg:text", SVG)
        assert visible_text(number) == figure and float(number.get("font-size")) == 24
        assert visible_text(label) == " ".join(caption.split()) and len(label) == 2
        assert_text_inside(tile, Bounds.from_size(LEFT + index * cell, NUMBERS_TOP, cell, NUMBER_HEIGHT))

    timeline = by_id(page, "utc-timeline")
    timeline_bounds = Bounds.from_size(LEFT, TIMELINE_TOP, RIGHT - LEFT, TIMELINE_HEIGHT)
    assert Bounds.from_rect(timeline.find("svg:rect", SVG)) == timeline_bounds
    assert_text_inside(timeline, timeline_bounds)
    match_text(timeline, "timeline-heading", "THE DAY IN UTC")
    events = timeline.findall("svg:g", SVG)
    assert len(events) == len(data["timeline"])
    for group, event in zip(events, data["timeline"], strict=True):
        cx, cy, radius = circle(group.find("svg:circle", SVG))
        assert timeline_bounds.contains(Bounds(cx - radius, cy - radius, cx + radius, cy + radius))
        labels = group.findall("svg:text", SVG)
        assert [visible_text(label) for label in labels] == [event["utc"], event["label"]]
        assert all(12.5 <= float(label.get("font-size")) <= 13 for label in labels)

    card_bounds = validate_cards(page, stories[:13])
    map_bounds, brief_bounds = validate_map_and_briefs(page, stories[:13], stories[13:])
    date_check = by_id(page, "date-check")
    date_bounds = Bounds.from_size(LEFT, DATE_CHECK_TOP, RIGHT - LEFT, DATE_CHECK_HEIGHT)
    assert Bounds.from_rect(date_check.find("svg:rect", SVG)) == date_bounds
    assert_text_inside(date_check, date_bounds)
    match_text(date_check, "date-check-heading", "DATE CHECK — LEFT OUT, NOT 5 DEC")
    match_text(date_check, "date-check-exclusions", " · ".join(f"{text} (4 Dec)" for text in EXCLUDED))
    legend = match_text(page, "status-legend", LEGEND)
    assert float(legend.find("svg:tspan", SVG).get("y")) == FOOTER_BASELINE

    bounds = [Bounds(LEFT, 12, RIGHT, 103), number_bounds, timeline_bounds,
              *card_bounds, map_bounds, brief_bounds, date_bounds,
              Bounds(LEFT, DATE_CHECK_TOP + DATE_CHECK_HEIGHT, RIGHT, PAGE - 10)]
    assert all(not a.overlaps(b) for a, b in combinations(bounds, 2)), "Page sections overlap"


def validate(land):
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    validate_data(data)
    entry = OUTPUTS[0]
    original = entry.read_bytes() if entry.exists() else None
    command = [sys.executable, str(HERE / "build.py"), "--land", str(land)]
    subprocess.run(command, check=True)
    first = tuple(path.read_bytes() for path in OUTPUTS)
    subprocess.run(command, check=True)
    second = tuple(path.read_bytes() for path in OUTPUTS)
    assert first == second, "Two builds produced different output bytes"
    assert original is None or original == second[0], "Existing entry.png did not match the rebuild"

    page = ElementTree.fromstring(second[1])
    validate_issue_layout(page, data)
    sizes = validate_type_and_dates(page)
    for path, size in ((entry, PAGE), (OUTPUTS[2], 300), (OUTPUTS[3], 512)):
        assert path.stat().st_size <= MAX_BYTES, f"{path.name} exceeds {MAX_BYTES:,} bytes"
        assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") and dimensions(path) == (size, size), f"Invalid {path}"
    assert second[0][24:26] == bytes((8, 3)), "Entry is not an 8-bit indexed PNG"
    with TemporaryDirectory() as directory:
        subprocess.run([sys.executable, str(ROOT / "main.py")], check=True,
                       env={**os.environ, "MAKEFUN_OUTPUT_DIR": directory})
        assert (Path(directory) / entry.name).read_bytes() == second[0], "main.py changed the entry bytes"
    total = len(data["stories"])
    print(f"Validated {total} stories across {len(CONTINENTS)} continents (13 cards and {total - 13} briefs).")
    print("Layout, map pin, text spacing and figure checks passed.")
    print(f"Off-date lint found 0 hits outside the date-check strip. Smallest rendered type {min(sizes):g}px.")
    print(f"Both builds and the main.py copy matched. Entry {len(second[0]):,} bytes at 1024×1024.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", type=Path, default=DEFAULT_LAND, help="Natural Earth land GeoJSON")
    validate(parser.parse_args().land)
