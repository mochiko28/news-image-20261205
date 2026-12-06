"""Validate story data, visible SVG copy, spacing and repeatable render outputs."""

import argparse
import json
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
    BRIEF_BAND, BRIEF_BAND_SIZE, BRIEF_BANNERS, BRIEF_COPY, BRIEF_HEADER, BRIEF_SIZE, BRIEF_TOP,
    CARD_COPY, CARD_FACTS, CARD_HEIGHT, CARD_ROW_GAP, CARD_SCENE, CARD_TOP, CARD_WIDTH, GUTTER,
    DATE_CHECK_FILL, DATE_CHECK_INK, DATE_CHECK_TOP, FOOTER_TOP, HEADLINE_CLEARANCE, KICKER_HEIGHT, LEAD_COPY, LEAD_HEIGHT,
    LEAD_SCENE, LEAD_TOP, LEAD_WIDTH, LEFT, MIN_TYPE, NUMBER_GAP, NUMBER_HEIGHT, NUMBER_WIDTH, NUMBERS,
    MUTED, NAVY, NEWS_INK, NUMBERS_TOP, PAGE, PREVIEW, REGION_GROUPS, RIGHT, SOURCES, SPORT_BAND, SPORT_HEIGHT,
    SPORT_SIZE, SPORT_TOP, STATUSES, WHITE,
    TIMELINE_STORIES, TIMELINE_TOP, brief_group, brief_layout, lint_copy, story_kicker, text_metrics,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = {"svg": "http://www.w3.org/2000/svg"}
TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
EARLIER = re.compile(r"\bFriday\b|\b4 Dec\b", re.IGNORECASE)
ISSUE_DATE = re.compile(r"\b(?:0?5\s+Dec(?:ember)?|Dec(?:ember)?\s+0?5)(?:,?\s+2026)?\b|\b2026-12-05\b",
                        re.IGNORECASE)
OFF_DATE_WORDING = re.compile(r"\bFri(?:day)?\b|\bsince\s+\d{1,2}\s+Dec(?:ember)?\b", re.IGNORECASE)
LEAD_IDS = (1, 2, 3)
CARD_IDS = (4, 5, 11, 7, 10, 8, 9, 15)
TIMELINE = (
    "03:00 Zaporizhzhia repair truce",
    "07:08 Fujian toll confirmed",
    "08:00 Gambia polls open",
    "13:05 Bitcoin hits a low",
    "14:59 Sanaa depot warning",
    "17:00 Gambia polls close",
    "19:17 Hasan executed",
    "21:00 Falcon 9 from Vandenberg",
)
DECK = "Russian barrage hits Ukraine · Gambians vote by marble · Nidal Hasan executed · Bitcoin slides, then rebounds"
FIGURE = re.compile(r"(?<![\w,.])~?[−€$]?\d+(?:[,.–:/]\d+)*(?:[a-zA-Z%+]+)?(?!\w)")
MONTH = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|"
         r"Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
DAY = r"\d{1,2}(?:\s*[-–—]\s*\d{1,2})?"
CALENDAR_DATE = re.compile(fr"\b(?:{DAY}\s+{MONTH}|{MONTH}\s+{DAY})(?:,?\s+\d{{4}})?\b"
                           r"|\b\d{4}-\d{2}-\d{2}\b", re.IGNORECASE)
OUTPUTS = (ROOT / "entry.png", *(HERE / "out" / name for name in ("page.svg", "preview300.png", "preview512.png")))

sys.path.insert(0, str(ROOT))
from main import dimensions


class Bounds(NamedTuple):
    left: float
    right: float
    top: float
    bottom: float

    def contains(self, other):
        return (self.left <= other.left <= other.right <= self.right
                and self.top <= other.top <= other.bottom <= self.bottom)

    def overlaps(self, other):
        return self.horizontal_gap(other) < 0 and self.vertical_gap(other) < 0

    def horizontal_gap(self, other):
        return max(self.left, other.left) - min(self.right, other.right)

    def vertical_gap(self, other):
        return max(self.top, other.top) - min(self.bottom, other.bottom)


def rect_bounds(node):
    x, y, w, h = (float(node.get(attr)) for attr in ("x", "y", "width", "height"))
    return Bounds(x, x + w, y, y + h)


def circle_bounds(node):
    x, y, r = (float(node.get(attr)) for attr in ("cx", "cy", "r"))
    return Bounds(x - r, x + r, y - r, y + r)


def by_id(node, element_id):
    result = node.find(f".//*[@id='{element_id}']")
    assert result is not None, f"Missing SVG element {element_id}"
    return result


def visible_text(node):
    return " ".join(fragment.strip() for fragment in node.itertext() if fragment.strip())


def figures(node):
    return [value.removeprefix("~") for value in FIGURE.findall(CALENDAR_DATE.sub("", visible_text(node)))]


def validate_figures(page):
    # Dates, story index markers and the issue's computed totals are navigation copy.
    navigation = {by_id(page, "masthead-counts"), by_id(page, "date-check-summary")}
    for node in page.findall(".//svg:g", SVG):
        if node.get("id", "").startswith("card-number-") or node.get("class") == "timeline-number":
            navigation.update(node.findall("svg:text", SVG))
    counts = Counter(value for node in page.findall(".//svg:text", SVG) if node not in navigation
                     for value in figures(node))
    repeated = {value: count for value, count in counts.items() if count > 2}
    assert not repeated, f"Figures shown more than twice: {repeated}"

    card_figures = set()
    for number in LEAD_IDS + CARD_IDS:
        headline, badge, fact = (set(figures(by_id(page, f"{part}-{number}")))
                                for part in ("headline", "badge", "fact"))
        assert not headline & badge, f"Story {number} badge repeats a headline figure"
        if number == 1:
            fact.discard("12")  # The Ukraine death toll also appears in Saturday in Numbers.
        card_figures.update(headline | badge | fact)
    tile_figures = {value for index in range(1, len(NUMBERS) + 1)
                    for value in figures(by_id(page, f"number-tile-{index}").find("svg:text", SVG))}
    assert len(tile_figures) == len(NUMBERS), "Repeated numbers tile"
    assert not tile_figures & card_figures, f"Tile figures already feature on cards: {tile_figures & card_figures}"


def text_boxes(panel):
    """Measure each line or mixed-weight span with room for its cap height."""
    scene_origins = {label: (float(scene.get("x")), float(scene.get("y")))
                     for scene in panel.findall(".//svg:svg", SVG) for label in scene.findall(".//svg:text", SVG)}
    for label in panel.findall(".//svg:text", SVG):
        assert label.get("transform") is None, "Text must use full-size fonts"
        offset_x, offset_y = scene_origins.get(label, (0, 0))
        for span in label.findall("svg:tspan", SVG):
            copy = visible_text(span)
            x, y = float(span.get("x")) + offset_x, float(span.get("y")) + offset_y
            size = float(span.get("font-size", label.get("font-size")))
            metrics = text_metrics(copy, size, bold=span.get("font-weight", label.get("font-weight")) == "bold",
                                   serif=label.get("font-family") == "FreeSerif")
            origin = x - metrics.advance * {"start": 0, "middle": .5, "end": 1}[label.get("text-anchor", "start")]
            yield label, copy, Bounds(origin + metrics.left, origin + metrics.right,
                                      y + metrics.top, y + metrics.bottom)


def validate_text_spacing(boxes):
    canvas = Bounds(LEFT - 1, RIGHT + 1, 0, PAGE)
    for _, copy, box in boxes:
        assert canvas.contains(box), f"Text outside the page margins: {copy!r} at {box}"
    for (_, a, first), (_, b, second) in combinations(boxes, 2):
        if first.horizontal_gap(second) >= 0:
            continue
        gap = first.vertical_gap(second)
        assert gap >= 2, f"{a!r} and {b!r} have a {gap:.2f}px vertical gap (need 2px)"


def validate_data(data):
    stories = data["stories"]
    ids = [story["id"] for story in stories]
    assert data["date"] == "Saturday 5 December 2026", "Incorrect issue date"
    assert len(stories) == len(set(ids)) and all(type(n) is int and n > 0 for n in ids), "Invalid story IDs"
    assert {story["region"] for story in stories} == REGION_GROUPS.keys(), "Incorrect region coverage"
    assert tuple(LEAD_COPY) == LEAD_IDS and tuple(CARD_COPY) == CARD_IDS, "Incorrect illustrated selection"
    illustrated_ids = set(LEAD_IDS + CARD_IDS)
    brief_ids = set(BRIEF_COPY)
    tile_ids = {number for number, _, _ in NUMBERS}
    assert not illustrated_ids & brief_ids and set(ids) == illustrated_ids | brief_ids | tile_ids, "Incorrect story selection"
    assert len(ids) == 36, "Incorrect story count"
    assert not tile_ids & brief_ids, "A brief repeats a numbers tile"
    assert not {17, 18, 21, 22, 28, 29, 30, 32, 34, 35, 40, 45, 49, 50, 51, 52, 53, 57, 58, 64, 66} & set(ids), (
        "An excluded brief remains in the issue"
    )
    assert {story["id"] for story in stories if story["field"] == "Sport"} == {14, 26, 61, 62, 63, 68}
    sports_briefs = [story for story in stories if story["id"] in brief_ids
                     and brief_group(story) == "sport-tech-science"]
    assert len(sports_briefs) == 5 and all(story["status"] == "CONFIRMED" for story in sports_briefs)
    assert CARD_FACTS.keys() == CARD_COPY.keys() and all(CARD_FACTS.values())
    assert tuple(f'{event["utc"]} {event["label"]}' for event in data["timeline"]) == TIMELINE, "Wrong timeline data"
    assert " · ".join(data["deck"]) == DECK and "outcomes" not in data, "Wrong masthead or outcomes data"
    for story in stories:
        number, utc = story["id"], story["utc"]
        assert story["date"] == "2026-12-05", f"Wrong story date for {number}"
        assert story["status"] in STATUSES, f"Unknown story status for {number}"
        has_location = "lat" in story or "lon" in story
        if story["region"] == "Global":
            assert not has_location, f"Global story {number} has a local location"
        elif has_location or number in LEAD_IDS + CARD_IDS:
            assert -90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180, f"Invalid coordinates for {number}"
        assert (utc is None and story.get("utc_note")) or (utc and re.fullmatch(fr"{TIME}(?:–{TIME})?", utc)), (
            f"Invalid UTC time or missing time note for {number}"
        )
        if utc and "–" in utc:
            start, end = utc.split("–")
            assert start < end, f"Reversed UTC time range for {number}"
        if "stamp_utc" in story:
            assert number in LEAD_IDS and re.fullmatch(TIME, story["stamp_utc"]), f"Invalid lead stamp for {number}"
        copy = " ".join(filter(None, (story["headline"], story.get("fact"))))
        context = story.get("date_context")
        if EARLIER.search(copy):
            assert context and EARLIER.search(context), f"Missing date context for {number}"
        if context:
            assert context in copy, f"Date context absent from story {number}"

    assert 2 <= len(data["excluded"]) <= 3
    for excluded in data["excluded"]:
        date = excluded.get("true_date", "").strip()
        assert date and not ISSUE_DATE.search(date), f'Incorrect excluded date for {excluded["text"]}'
    indexed = {story["id"]: story for story in stories}
    for number, utc in ((13, "14:58"), (43, "05:49"), (60, "21:00"), (67, "22:31")):
        assert number in brief_ids and indexed[number]["utc"] == utc, f"Missing timed brief {number}"
    for number, value, _ in NUMBERS:
        story = indexed[number]
        copy = " ".join(story.get(field, "") for field in ("headline", "fact", "badge"))
        assert re.search(fr"(?<![\d,$]){re.escape(value)}(?![\d,+])", copy), f"{value!r} missing from story {number}"
    assert sum(indexed[number]["place"] == "The Gambia" for number, _, _ in NUMBERS) <= 1
    fujian, iran = indexed[5], indexed[44]
    assert (fujian["region"], fujian["status"], fujian["source"], fujian["utc"], fujian["lat"], fujian["lon"]) == (
        "Asia", "OFFICIAL", "Xinhua · Reuters", "07:08", 27.3, 120.2,
    ), "Incorrect Fujian attribution, location or time"
    assert iran["region"] == "Middle East" and iran["status"] == "CLAIM" and (
        iran["headline"] == "IRGC claims it seized a US drone boat; US has not confirmed"
    ), "Incorrect Iran brief"
    illustrated = [indexed[number] for number in LEAD_IDS + CARD_IDS]
    assert all(story["tier"] == ("lead" if story["id"] in LEAD_IDS else "card") for story in illustrated)
    assert all(indexed[number]["tier"] == "brief" for number in brief_ids)
    assert all(indexed[number]["tier"] == "number" for number in tile_ids - illustrated_ids - brief_ids)
    for field in ("scene", "badge"):
        assert len({story[field] for story in illustrated}) == 11, f"Duplicate illustrated-story {field}"
    assert len({story["region"] for story in illustrated}) >= 5
    assert sum(story["region"] == "Americas" for story in illustrated) >= 2
    assert len({story["field"] for story in illustrated}) >= 6
    lint_copy(data)
    return indexed


def validate_chip(chip, copy, size, boundary):
    plate, label = chip
    bounds = circle_bounds(plate) if plate.tag == f"{{{SVG['svg']}}}circle" else rect_bounds(plate)
    assert boundary.contains(bounds), f"Chip {copy!r} outside its panel"
    assert visible_text(label) == copy and float(label.get("font-size")) >= size and label.get("font-weight") == "bold"
    assert all(bounds.contains(box) for _, _, box in text_boxes(chip)), f"Chip text {copy!r} does not fit"
    return bounds, label


def validate_story_panel(panel, story, display_number, expected_panel, lead):
    number = story["id"]
    w, h, scene_h = (LEAD_WIDTH, LEAD_HEIGHT, LEAD_SCENE) if lead else (CARD_WIDTH, CARD_HEIGHT, CARD_SCENE)
    x, y = expected_panel
    panel_box = Bounds(x, x + w, y, y + h)
    assert rect_bounds(panel.find("svg:rect", SVG)) == panel_box, f"Wrong card position or size for {number}"
    scene = by_id(panel, f'scene-{story["scene"]}')
    scene_box = Bounds(x, x + w, y, y + scene_h)
    assert rect_bounds(scene) == scene_box, f"Scene {number} does not fill the card width"
    scene_id = scene.get("id")
    clip = by_id(scene, f"{scene_id}-clip")
    assert rect_bounds(clip[0]) == Bounds(0, w, 0, scene_h), f"Wrong scene clip for {number}"
    paint = by_id(scene, f"{scene_id}-paint")
    clipped = scene.find(f'svg:g[@clip-path="url(#{scene_id}-clip)"]', SVG)
    painted = clipped.find(f'svg:g[@filter="url(#{scene_id}-paint)"]', SVG)
    assert painted is not None, f"Missing clipped paint for {number}"
    assert painted.find(".//svg:text", SVG) is None, f"Filter would affect text for story {number}"
    noise = paint.find("svg:feTurbulence", SVG)
    assert noise.get("type") == "fractalNoise" and float(noise.get("baseFrequency")) <= .04
    assert int(noise.get("seed")) == number
    assert 0 < float(paint.find("svg:feDisplacementMap", SVG).get("scale")) <= 3
    for primitive in ("feGaussianBlur", "feDiffuseLighting", "feComponentTransfer"):
        assert paint.find(f"svg:{primitive}", SVG) is not None, f"Scene {number} misses {primitive}"
    channels = paint.find("svg:feComponentTransfer", SVG)
    assert len(channels) == 3 and all(
        channel.get("type") == "discrete" and 10 <= len(channel.get("tableValues").split()) <= 12
        for channel in channels
    ), f"Wrong posterization for scene {number}"
    subjects = clipped.find('svg:g[@class="scene-subjects"]', SVG)
    assert subjects is not None and len(subjects) and subjects.get("filter") is None

    headline = by_id(panel, f"headline-{number}")
    copy = LEAD_COPY[number] if lead else CARD_COPY[number]
    headline_copy, badge = copy[0], copy[-1]
    assert visible_text(headline) == " ".join(headline_copy.split()) and 1 <= len(headline) <= 2
    assert visible_text(headline) == story["headline"] and badge.casefold() == story["badge"].casefold()
    minimum, maximum = (28, 30) if lead else (21, 22)
    assert minimum <= float(headline.get("font-size")) <= maximum and headline.get("font-weight") == "bold"
    fact = by_id(panel, f"fact-{number}")
    fact_copy = story["why_it_matters"] if lead else CARD_FACTS[number]
    assert visible_text(fact) == " ".join(fact_copy.split()) and len(fact) == len(fact_copy.splitlines())
    fact_size = float(fact.get("font-size"))
    assert fact_size >= (16 if lead else 14 if number == 8 else 15)
    assert float(fact[0].get("y")) > float(headline[-1].get("y")), f"Story {number} fact must sit below its headline"
    if not lead:
        assert fact.get("fill") == NAVY
    source = by_id(panel, f"source-{number}")
    assert visible_text(source) == story["source"] and float(source.get("font-size")) >= (14 if lead else MIN_TYPE)
    assert len(source) == 1
    text_area = Bounds(x, x + w, scene_box.bottom, y + h)
    kicker = by_id(panel, f"kicker-{number}")
    band, kicker_label = validate_chip(kicker, story_kicker(story), 15, scene_box if lead else text_area)
    assert visible_text(kicker_label).isupper() and len(kicker_label) == 1
    kicker_top = scene_box.bottom - KICKER_HEIGHT if lead else scene_box.bottom
    assert band == Bounds(x, x + w, kicker_top, kicker_top + KICKER_HEIGHT)
    obstacles = [
        validate_chip(by_id(panel, f"card-number-{display_number}"), str(display_number), 18 if lead else MIN_TYPE,
                      scene_box if lead else band),
        validate_chip(by_id(panel, f"badge-{number}"), badge, 17 if lead else 15, scene_box),
        validate_chip(by_id(panel, f"status-{number}"), story["status"], 14 if lead else MIN_TYPE,
                      text_area),
    ]
    if lead:
        stamp = "SAT 5 DEC"
        if story.get("stamp_utc"):
            stamp += f' · {story["stamp_utc"]} UTC'
        stamp_node = by_id(panel, f"lead-date-{number}")
        stamp_bounds, stamp_label = validate_chip(stamp_node, stamp, 15, scene_box)
        assert stamp_node[0].get("fill") == NAVY and stamp_label.get("fill") == WHITE
        assert not stamp_bounds.overlaps(band)
        obstacles.append((stamp_bounds, stamp_label))
    for (a, _), (b, _) in combinations(obstacles, 2):
        assert not a.overlaps(b), f"Story {number} chips overlap"
    badge_box, status_box = obstacles[1][0], obstacles[2][0]
    assert not band.overlaps(badge_box) and not band.overlaps(status_box), f"Story {number} kicker overlaps a chip"
    assert max(badge_box.vertical_gap(status_box), badge_box.horizontal_gap(status_box)) >= 2, (
        f"Story {number} figure badge and status chip need 2px clearance"
    )
    source_box = next(box for label, _, box in text_boxes(panel) if label is source)
    assert source_box.horizontal_gap(status_box) >= 2 and source_box.vertical_gap(status_box) < 0, (
        f"Story {number} source must sit alongside its status"
    )
    on_scene = set(scene.findall(".//svg:text", SVG))
    on_scene.add(obstacles[1][1])
    if lead:
        on_scene.update((obstacles[0][1], kicker_label, stamp_label))
    boxes = list(text_boxes(panel))
    for label, text, box in boxes:
        assert panel_box.contains(box), f"Story {number} text {text!r} outside its card"
        assert scene_box.contains(box) if label in on_scene else not box.overlaps(scene_box), (
            f"Story {number} art boundary intersects {text!r}"
        )
        for obstacle, own_label in obstacles:
            assert label is own_label or not box.overlaps(obstacle), f"Story {number} chip intersects {text!r}"
    clearance = min(box.top - max(scene_box.bottom, band.bottom) for label, _, box in boxes if label is headline)
    assert clearance >= HEADLINE_CLEARANCE, f"Story {number} headline clearance is {clearance:.2f}px"
    return clearance


def validate_briefs(page, stories):
    briefs = by_id(page, "briefs")
    assert "ALSO ON SATURDAY 5 DECEMBER" in visible_text(briefs)
    brief_bounds = Bounds(LEFT, RIGHT, BRIEF_TOP + BRIEF_HEADER, TIMELINE_TOP)
    rendered = []
    bands = []
    item_boxes = []
    for group, (region, (band_x, band_top, band_width), items) in zip(
            briefs.findall("svg:g", SVG), brief_layout(stories), strict=True):
        assert group.get("id") == f"brief-group-{region}" and items, "Invalid brief group"
        title, (fill, ink) = BRIEF_BANNERS[region]
        tag = group[0]
        assert tag.get("id") == f"brief-region-{region}", f"Missing brief banner for {region}"
        bounds, label = validate_chip(tag, title, BRIEF_BAND_SIZE, brief_bounds)
        sport = region == "sport-tech-science"
        if not sport:
            assert len(items) == 4 and 21 <= BRIEF_SIZE <= 22, f"Incorrect brief count or size for {region}"
        assert bounds == Bounds(band_x, band_x + band_width, band_top, band_top + (SPORT_BAND if sport else BRIEF_BAND))
        assert tag[0].get("fill") == fill and label.get("fill") == ink and fill != ink
        bands.append(bounds)
        top, bottom = ((SPORT_TOP, SPORT_TOP + SPORT_HEIGHT) if sport else (brief_bounds.top, SPORT_TOP - 3))
        inset = 2 if sport else 0
        for brief, (number, x, item_width, baseline) in zip(group[1:], items, strict=True):
            assert brief.get("id") == f"brief-{number}", "Brief reading order changed"
            assert brief_group(stories[number]) == region, f"Brief {number} in wrong group"
            rendered.append(number)
            headline = by_id(brief, f"headline-{number}")
            assert len(headline) == 2 and headline[0].get("font-weight") == "bold"
            assert all(float(span.get("y")) == baseline for span in headline)
            assert float(headline.get("font-size")) == (SPORT_SIZE if sport else BRIEF_SIZE)
            assert headline.get("fill") == NEWS_INK, f"Wrong brief text color for {number}"
            lead, rest = BRIEF_COPY[number]
            assert tuple(map(visible_text, headline)) == (lead, rest), f"Wrong brief copy for {number}"
            if stories[number]["status"] == "LIVE":
                assert re.fullmatch(r"· LIVE \d+′", rest), f"Missing live score context for {number}"
            if number == 20:
                assert stories[number]["status"] == "REPORTED" and "put at 37" in rest
            item_bounds = Bounds(x + inset, x + item_width - inset, top, bottom)
            assert brief_bounds.contains(item_bounds), f"Brief {number} extends past the brief panel"
            for _, copy, box in text_boxes(brief):
                assert item_bounds.contains(box), f"Brief {number} outside its space: {copy!r}"
                item_boxes.append((copy, box))
    assert not any(a.overlaps(b) for a, b in combinations(bands, 2)), "Brief banners overlap"
    for band in bands:
        for copy, box in item_boxes:
            assert box.horizontal_gap(band) >= 2 or box.vertical_gap(band) >= 2, (
                f"Brief intersects a banner: {copy!r}"
            )
    assert len(bands) == len(BRIEF_BANNERS), "Incorrect brief banners"
    assert len(rendered) == len(BRIEF_COPY) and set(rendered) == BRIEF_COPY.keys(), "Incorrect brief coverage"


def validate_issue_copy(page, data):
    assert visible_text(by_id(page, "masthead-date")) == data["date"]
    assert 56 <= float(by_id(page, "masthead-date").get("font-size")) <= 60
    regions = {story["region"] for story in data["stories"]}
    assert visible_text(by_id(page, "masthead-counts")) == f'{len(data["stories"])} STORIES · {len(regions)} REGIONS · TIMES UTC'
    assert float(by_id(page, "masthead-counts").get("font-size")) >= 18
    deck = by_id(page, "masthead-deck")
    assert visible_text(deck) == DECK and len(deck) == 1 and float(deck.get("font-size")) >= 18
    numbers = by_id(page, "saturday-numbers")
    assert visible_text(by_id(numbers, "numbers-heading")) == "SATURDAY IN NUMBERS"
    tiles = numbers.findall("svg:g", SVG)
    assert len(tiles) == len(NUMBERS) == 6
    for index, (tile, (_, value, caption)) in enumerate(zip(tiles, NUMBERS, strict=True)):
        x = LEFT + index * (NUMBER_WIDTH + NUMBER_GAP)
        bounds = Bounds(x, x + NUMBER_WIDTH, NUMBERS_TOP, NUMBERS_TOP + NUMBER_HEIGHT)
        assert rect_bounds(tile.find("svg:rect", SVG)) == bounds
        assert bounds.right <= RIGHT and bounds.bottom <= LEAD_TOP
        numeral, description = tile.findall("svg:text", SVG)
        assert visible_text(numeral) == value and visible_text(description) == caption
        min_numeral_size = 20 if len(description) == 2 else 24
        assert min_numeral_size <= float(numeral.get("font-size")) <= 26 and numeral.get("font-weight") == "bold"
        assert 13 <= float(description.get("font-size")) <= 14 and len(numeral) == 1 and 1 <= len(description) <= 2
        assert all(bounds.contains(box) for _, _, box in text_boxes(tile)), f"Number tile {index + 1} overflows"
    timeline = by_id(page, "timeline")
    assert visible_text(timeline.find("svg:text", SVG)) == "THE DAY IN UTC"
    for index, (copy, story_id) in enumerate(zip(TIMELINE, TIMELINE_STORIES, strict=True), 1):
        node = by_id(timeline, f"timeline-{index}")
        labels = node.findall("svg:text", SVG)
        assert " ".join(map(visible_text, labels)) == copy, f"Wrong timeline event {index}"
        assert all(float(label.get("font-size")) >= 15 for label in labels) and labels[-1].get("fill") == NEWS_INK
        marker = node.find('svg:g[@class="timeline-number"]', SVG)
        if story_id is None:
            assert marker is None
        else:
            display_number = (LEAD_IDS + CARD_IDS).index(story_id) + 1
            assert marker is not None and visible_text(marker) == str(display_number)
    assert page.find(".//*[@id='outcomes']") is None
    date_check = by_id(page, "date-check")
    band = date_check.find("svg:rect", SVG)
    bounds = rect_bounds(band)
    assert bounds == Bounds(0, PAGE, DATE_CHECK_TOP, FOOTER_TOP) and 56 <= bounds.bottom - bounds.top <= 64
    assert band.get("fill") == DATE_CHECK_FILL
    summary = by_id(date_check, "date-check-summary")
    assert visible_text(summary) == (
        f'DATE CHECK ✓ All {len(data["stories"])} stories happened or were first reported Sat 5 Dec 2026 (UTC)'
    )
    assert len(summary) == 1 and 24 <= float(summary.get("font-size")) <= 26 and summary.get("font-weight") == "bold"
    exclusions = by_id(date_check, "date-check-exclusions")
    assert visible_text(exclusions) == "Left out, not 5 Dec: " + " · ".join(
        f'{item["text"]} ({item["true_date"]})' for item in data["excluded"]
    )
    assert len(exclusions) == 1 and 18 <= float(exclusions.get("font-size")) <= 20
    assert all(label.get("fill") == DATE_CHECK_INK and bounds.contains(box) for label, _, box in text_boxes(date_check))
    sources = by_id(page, "sources")
    assert visible_text(sources) == SOURCES
    assert float(sources.get("font-size")) >= 14 and sources.get("fill") == MUTED
    assert page.find(".//*[@id='map-clip']") is None and page.find(".//*[@id='status-legend']") is None


def validate():
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    stories = validate_data(data)
    entry = OUTPUTS[0]
    original = entry.read_bytes() if entry.exists() else None
    command = [sys.executable, str(HERE / "build.py")]
    subprocess.run(command, check=True)
    first = tuple(path.read_bytes() for path in OUTPUTS)
    subprocess.run(command, check=True)
    second = tuple(path.read_bytes() for path in OUTPUTS)
    assert first == second, "Two builds produced different output bytes"
    assert original is None or original == second[0], "Existing entry.png did not match the rebuild"

    page = ElementTree.fromstring(second[1])
    date_exclusions = by_id(by_id(page, "date-check"), "date-check-exclusions")
    sizes = Counter()
    for label in page.findall(".//svg:text", SVG):
        copy = visible_text(label)
        assert not PREVIEW.search(copy), f"Preview wording in rendered text: {copy!r}"
        if label is not date_exclusions:
            assert not OFF_DATE_WORDING.search(copy) and all(
                ISSUE_DATE.fullmatch(date) for date in CALENDAR_DATE.findall(copy)
            ), f"Off-date wording in rendered text: {copy!r}"
        assert len(label) and not (label.text or "").strip(), f"Unmeasured SVG text in {copy!r}"
        for part in label.iter():
            if part is label or "font-size" in part.attrib:
                size = float(part.get("font-size", "0"))
                assert size >= MIN_TYPE, f"Type below {MIN_TYPE}px: {copy!r}"
                sizes[size] += 1

    illustrated = page.findall("svg:g", SVG)
    assert [node.get("id") for node in illustrated if node.get("id", "").startswith("story-")] == [
        f"story-{number}" for number in LEAD_IDS + CARD_IDS
    ], "Wrong illustrated-story order or coverage"
    clearances = []
    for ids, columns, top, w, h in ((LEAD_IDS, 3, LEAD_TOP, LEAD_WIDTH, LEAD_HEIGHT),
                                    (CARD_IDS, 4, CARD_TOP, CARD_WIDTH, CARD_HEIGHT)):
        for index, number in enumerate(ids):
            row, col = divmod(index, columns)
            lead = ids is LEAD_IDS
            position = LEFT + (w + GUTTER) * col, top + (h + (GUTTER if lead else CARD_ROW_GAP)) * row
            display_number = index + 1 if lead else len(LEAD_IDS) + index + 1
            clearances.append(validate_story_panel(by_id(page, f"story-{number}"), stories[number], display_number,
                                                   position, lead))
    validate_briefs(page, stories)
    validate_issue_copy(page, data)
    validate_figures(page)
    validate_text_spacing(list(text_boxes(page)))
    for path, size in ((entry, PAGE), (OUTPUTS[2], 300), (OUTPUTS[3], 512)):
        assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") and dimensions(path) == (size, size), f"Invalid {path}"
    assert second[0][24:26] == bytes((8, 3)), "Entry is not an 8-bit indexed PNG"
    assert len(second[0]) <= 200_000, "Entry exceeds 200,000 bytes"
    with TemporaryDirectory() as directory:
        subprocess.run([sys.executable, str(ROOT / "main.py")], check=True,
                       env={**os.environ, "MAKEFUN_OUTPUT_DIR": directory})
        assert (Path(directory) / entry.name).read_bytes() == second[0], "main.py changed the entry bytes"
    histogram = ", ".join(f"{size:g}px × {count}" for size, count in sorted(sizes.items()))
    numbers_only = {number for number, _, _ in NUMBERS} - set(LEAD_IDS + CARD_IDS) - BRIEF_COPY.keys()
    print(f"Validated {len(stories)} stories across {len(REGION_GROUPS)} regions "
          f"({len(LEAD_IDS)} leads, {len(CARD_IDS)} cards, {len(BRIEF_COPY)} briefs, {len(numbers_only)} numbers-only).")
    print(f"Overlap checks passed. Minimum illustrated headline clearance {min(clearances):.2f}px.")
    print("Figure checks passed.")
    print(f"Preview and off-date lint found 0 hits outside the date-check exclusions. Type histogram {histogram}.")
    print(f"Both builds and the main.py copy matched. Entry {len(second[0])} bytes at 1024×1024.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", type=Path, help=argparse.SUPPRESS)  # Accept the previous check invocation.
    parser.parse_args()
    validate()
