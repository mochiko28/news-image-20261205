"""Validate the story data, visible SVG labels and repeatable render outputs."""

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
from xml.etree import ElementTree

from build import (
    HEADLINE_CLEARANCE, LEFT, MAP_HEIGHT, MAP_TOP, MAP_WIDTH, NAVY, PREVIEW, REGIONS, REGION_TAGS, WHITE,
    lint_copy, project, text_metrics,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = {"svg": "http://www.w3.org/2000/svg"}
STATUSES = {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"}
DEFAULT_LAND = Path("/work/.tmp/data/ne_110m_land.geojson")
TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
EARLIER = re.compile(r"\bFriday\b|\b4 Dec\b", re.IGNORECASE)
ISSUE_DATE = re.compile(r"\b0?5\s+Dec(?:ember)?\b|\bDec(?:ember)?\s+0?5\b|\b2026-12-05\b", re.IGNORECASE)
TIMELINE = (
    "03:00 Nuclear plant truce",
    "04:39 Riyadh missile downed",
    "07:08 Fujian toll 26",
    "08:00 Gambia polls open",
    "13:05 Bitcoin falls to $41,400",
    "14:00 Rome march",
    "17:00 Gambia polls close",
    "19:17 Hasan executed",
)
OUTCOMES = (
    "Outcomes, not previews: Hasan executed 19:17 UTC · Reko Diq siege over · "
    "Gambia count under way · Bitcoin $41,400 at 13:05 UTC."
)

sys.path.insert(0, str(ROOT))
from main import MAX_BYTES, dimensions


def output_bytes():
    return tuple(path.read_bytes() for path in (
        ROOT / "entry.png", HERE / "out/page.svg", HERE / "out/preview300.png",
    ))


def story_text(story):
    return " ".join(filter(None, (story["headline"], story.get("fact"))))


def visible_text(node):
    return " ".join(node.itertext())


def text_boxes(panel):
    """Measure each SVG line's ink bounds with room for its cap height."""
    for label in panel.findall(".//svg:text", SVG):
        scale = 1
        if transform := label.get("transform"):
            match = re.fullmatch(r"scale\(1 ([\d.]+)\)", transform)
            assert match is not None, f"Unsupported text transform in {panel.get('id')}: {transform}"
            scale = float(match[1])
        for span in label.findall("svg:tspan", SVG) or [label]:
            copy = visible_text(span)
            if not copy.strip():
                continue
            x = float(span.get("x", label.get("x", "0")))
            y = float(span.get("y", label.get("y", "0")))
            metrics = text_metrics(
                copy, float(span.get("font-size", label.get("font-size"))),
                bold=span.get("font-weight", label.get("font-weight")) == "bold",
                serif=span.get("font-family", label.get("font-family")) == "FreeSerif",
                italic=span.get("font-style", label.get("font-style")) == "italic",
            )
            anchor = label.get("text-anchor", "start")
            origin = x - metrics.advance * {"start": 0, "middle": .5, "end": 1}[anchor]
            yield (label, copy, origin + metrics.left, origin + metrics.right,
                   (y + metrics.top) * scale, (y + metrics.bottom) * scale)


def validate_text_spacing(panel):
    for a, b in combinations(text_boxes(panel), 2):
        label_a, copy_a, left_a, right_a, top_a, bottom_a = a
        label_b, copy_b, left_b, right_b, top_b, bottom_b = b
        if label_a is label_b or max(left_a, left_b) >= min(right_a, right_b):
            continue
        gap = max(top_a, top_b) - min(bottom_a, bottom_b)
        assert gap >= 2, f"{panel.get('id')}: {copy_a!r} and {copy_b!r} have a {gap:.2f}px vertical gap (need 2px)"


def center(circle):
    return float(circle.get("cx")), float(circle.get("cy"))


def rect_bounds(node):
    x, y, width, height = (float(node.get(attr)) for attr in ("x", "y", "width", "height"))
    return x, x + width, y, y + height


def segments_cross(a, b, c, d):
    def side(start, end, point):
        return ((end[0] - start[0]) * (point[1] - start[1])
                - (end[1] - start[1]) * (point[0] - start[0]))

    return (side(a, b, c) * side(a, b, d) < 0
            and side(c, d, a) * side(c, d, b) < 0)


def validate_map(page, illustrated):
    pins = {
        story["id"]: page.find(f'svg:g[@id="pin-{story["id"]}"]/svg:circle', SVG)
        for story in illustrated
    }
    assert all(pin is not None for pin in pins.values()), "Missing map pin circle"
    for (a_id, a), (b_id, b) in combinations(pins.items(), 2):
        radius = sum(float(pin.get("r")) + float(pin.get("stroke-width")) / 2 for pin in (a, b))
        assert math.dist(center(a), center(b)) >= radius, f"Map pins {a_id} and {b_id} overlap"
    segments = {}
    for story in illustrated:
        number = story["id"]
        x, y = point = center(pins[number])
        assert LEFT + 10 <= x <= LEFT + MAP_WIDTH - 10 and MAP_TOP + 10 <= y <= MAP_TOP + MAP_HEIGHT - 10, (
            f"Pin {number} is clipped at the map edge"
        )
        leader = page.find(f"svg:g[@id='leader-{number}']", SVG)
        if story["region"] == "Global":
            assert leader is None, f"Global story {number} has a geographic leader line"
            continue
        anchor = tuple(round(value, 2) for value in project(story["lon"], story["lat"]))
        if leader is None:
            assert point == anchor, f"Pin {number} differs from its projected coordinates"
            continue
        assert center(leader.find("svg:circle", SVG)) == anchor, f"Anchor {number} is misplaced"
        assert leader.find("svg:path", SVG).get("d") == f"M{anchor[0]:.2f} {anchor[1]:.2f}L{x:.2f} {y:.2f}", (
            f"Leader {number} does not connect its anchor and label"
        )
        assert 0 < math.dist(anchor, point) <= 30, f"Leader {number} must be short"
        segments[number] = (anchor, point)
    for a, b in combinations(segments, 2):
        assert not segments_cross(*segments[a], *segments[b]), f"Map leaders {a} and {b} cross"


def validate_story_panel(story, panel, headline, fact, boxes):
    number = story["id"]
    rendered_labels = [visible_text(node) for node in panel.findall("svg:text", SVG)]
    assert story["status"] in rendered_labels, f"Missing status for story {number}"
    assert float(headline.get("font-size")) >= 19, f"Illustrated headline too small for story {number}"
    assert len(headline) <= 2, f"Illustrated headline exceeds two lines for story {number}"
    scene = panel.find("svg:svg", SVG)
    minimum, maximum = (110, 120) if story["tier"] == "lead" else (66, 80)
    assert scene is not None and float(scene.get("width")) > 190, f"Scene too narrow for story {number}"
    assert minimum <= float(scene.get("height")) <= maximum, f"Wrong scene height for story {number}"
    badge = panel.find(f"svg:g[@id='badge-{number}']", SVG)
    assert badge is not None, f"Missing badge for story {number}"
    plate, badge_label = badge
    assert visible_text(badge_label) == story["badge"].upper(), f"Wrong badge for story {number}"
    assert float(fact.get("font-size")) >= 13.5, f"Fact text too small for story {number}"
    assert (len(badge_label) == 1 and float(badge_label.get("font-size")) >= 17
            and badge_label.get("font-weight") == "bold" and badge_label.get("fill") == WHITE
            and plate.get("fill") == NAVY), f"Invalid badge styling for story {number}"
    left, top, width, height = (float(scene.get(attr)) for attr in ("x", "y", "width", "height"))
    x, y, w, h = (float(plate.get(attr)) for attr in ("x", "y", "width", "height"))
    assert x >= left and 0 <= left + width - x - w <= 6 and 0 <= y - top <= 6 and y + h < top + height / 2, (
        f"Badge is outside the top right corner for story {number}"
    )
    kicker = panel.find(f"svg:g[@id='kicker-{number}']", SVG)
    assert kicker is not None, f"Missing kicker for story {number}"
    kicker_plate, kicker_label = kicker
    expected_kicker = " · ".join(filter(None, (story["place"], story["field"]))).upper()
    assert visible_text(kicker_label) == expected_kicker, f"Wrong kicker for story {number}"
    marker = panel.find(f"svg:g[@id='card-number-{number}']", SVG)
    assert marker is not None, f"Missing number badge for story {number}"
    circle, number_label = marker
    cx, cy = center(circle)
    radius = float(circle.get("r")) + float(circle.get("stroke-width", "1")) / 2
    scene_box, kicker_box = rect_bounds(scene), rect_bounds(kicker_plate)
    obstacles = (
        ("scene", scene_box, (badge_label, kicker_label, number_label)),
        ("kicker band", kicker_box, (kicker_label,)),
        ("badge", rect_bounds(plate), (badge_label,)),
        ("number badge", (cx - radius, cx + radius, cy - radius, cy + radius), (number_label,)),
    )
    for name, (left, right, top, bottom), allowed in obstacles:
        for label, copy, x1, x2, y1, y2 in boxes:
            if label in allowed:
                continue
            assert max(left, x1) >= min(right, x2) or max(top, y1) >= min(bottom, y2), (
                f"Story {number} {name} intersects text {copy!r}"
            )
    headline_top = min(y1 for label, _, _, _, y1, _ in boxes if label is headline)
    clearance = headline_top - max(scene_box[3], kicker_box[3])
    assert clearance >= HEADLINE_CLEARANCE, (
        f"Story {number} headline clearance is {clearance:.2f}px (need {HEADLINE_CLEARANCE}px)"
    )
    if story["tier"] == "lead":
        why = panel.find(f"svg:text[@id='why-it-matters-{number}']", SVG)
        assert why is not None and visible_text(why) == f'WHY IT MATTERS · {story["why_it_matters"]}', (
            f"Missing context line for lead {number}"
        )
        assert len(why) == 1 and float(why.get("font-size")) >= 13.5, f"Invalid lead context for {number}"
    return clearance


def validate(land):
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    stories = data["stories"]
    ids = [story["id"] for story in stories]
    assert data["date"] == "Saturday 5 December 2026", "Incorrect issue date"
    assert all(story["date"] == "2026-12-05" for story in stories), "A story has the wrong date"
    assert all(type(number) is int and number > 0 for number in ids), "Invalid story number"
    assert len(set(ids)) == len(ids), "Duplicate story numbers"
    assert {story["status"] for story in stories} <= STATUSES, "Unknown story status"
    assert {story["region"] for story in stories} <= set(REGIONS), "Unknown story region"

    leads, cards, briefs = (
        [story for story in stories if story["tier"] == tier]
        for tier in ("lead", "card", "brief")
    )
    assert [story["id"] for story in leads] == list(range(1, 4)), "Incorrect lead IDs"
    assert [story["id"] for story in cards] == list(range(4, 16)), "Incorrect card IDs"
    assert len(briefs) == 29 and len(stories) == 44, "Incorrect story count"
    badges = [story["badge"].upper() for story in leads + cards]
    assert len(set(badges)) == len(badges), "Duplicate illustrated-story badges"
    lint_copy(data)
    assert len({story["scene"] for story in cards}) == len(cards), "Card scenes must be distinct"
    fujian = next(story for story in cards if story["headline"] == "Fujian tunnel fire kills 26")
    assert (fujian["region"], fujian["status"], fujian["source"], fujian["utc"]) == (
        "Asia", "OFFICIAL", "Xinhua · Reuters", "07:08",
    ), "Incorrect Fujian attribution or time"
    assert (fujian["lat"], fujian["lon"]) == (27.3, 120.2), "Incorrect Fuding coordinates"
    iran = next(story for story in briefs if story["id"] == 44)
    assert iran["region"] == "Middle East" and iran["status"] == "CLAIM" and (
        iran["headline"] == "IRGC claims it seized a US drone boat; US has not confirmed"
    ), "Incorrect Iran brief"
    expected = Counter(str(story["id"]) for story in leads + cards)
    contexts = []
    for story in stories:
        number = story["id"]
        has_location = "lat" in story or "lon" in story
        if story["region"] == "Global":
            assert not has_location, f"Global story {number} has a local map location"
        elif story["tier"] != "brief" or has_location:
            assert -90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180, f"Invalid coordinates for {number}"
        if story["tier"] != "brief":
            assert story["badge"], f"Missing badge for story {number}"
        assert (story["utc"] is None and story.get("utc_note")) or (
            story["utc"] and re.fullmatch(fr"{TIME}(?:–{TIME})?", story["utc"])
        ), f"Invalid UTC time or missing time note for {number}"
        if story["utc"] and "–" in story["utc"]:
            start, end = story["utc"].split("–")
            assert start < end, f"Reversed UTC time range for {number}"
        copy = story_text(story)
        matched = EARLIER.search(copy)
        context = story.get("date_context")
        if matched:
            assert context and context in copy and EARLIER.search(context), f"Missing visible date context for {number}"
        if context:
            assert context in copy, f"Date context is absent from story {number}"
            contexts.append(f'{number} ({context})')

    assert tuple(f'{item["utc"]} {item["label"]}' for item in data["timeline"]) == TIMELINE, "Wrong timeline copy"
    for item in data["excluded"]:
        true_date = item.get("true_date", "").strip()
        assert true_date and not ISSUE_DATE.search(true_date), f'Incorrect true date for {item["text"]}'

    entry = ROOT / "entry.png"
    original = entry.read_bytes() if entry.exists() else None
    command = [sys.executable, str(HERE / "build.py"), "--land", str(land)]
    subprocess.run(command, check=True)
    first = output_bytes()
    subprocess.run(command, check=True)
    second = output_bytes()
    assert first == second, "Two builds produced different output bytes"
    if original is not None:
        assert original == second[0], "Existing entry.png did not match the rebuild"

    page = ElementTree.fromstring(second[1])
    for prefix in ("pin-", "story-"):
        elements = [node for node in page.iter() if node.get("id", "").startswith(prefix)]
        visible_ids = Counter(node.get("id")[len(prefix):] for node in elements)
        assert visible_ids == expected, f"{prefix} labels do not match illustrated story numbers"
        for node in elements:
            number = node.get("id")[len(prefix):]
            assert any(label.text == number for label in node.findall(".//svg:tspan", SVG)), (
                f"Missing visible number in {node.get('id')}"
            )
    validate_map(page, leads + cards)

    card_boxes = [
        page.find(f'.//svg:g[@id="story-{story["id"]}"]/svg:rect', SVG)
        for story in cards
    ]
    rows = Counter(box.get("y") for box in card_boxes)
    columns = Counter(box.get("x") for box in card_boxes)
    positions = {(box.get("x"), box.get("y")) for box in card_boxes}
    assert sorted(rows.values()) == [4] * 3 and sorted(columns.values()) == [3] * 4 and len(positions) == 12, (
        "Cards do not form a three-by-four grid"
    )

    brief_block = page.find("svg:g[@id='briefs']", SVG)
    validate_text_spacing(brief_block)
    wide, *brief_columns = brief_block.findall("svg:g", SVG)
    assert wide.get("id") == f'brief-{iran["id"]}', "The Iran brief needs a full-width row"
    assert [column.get("id") for column in brief_columns] == ["brief-column-1", "brief-column-2"], (
        "Expected two brief columns below the Iran brief"
    )
    briefs.remove(iran)
    briefs.sort(key=lambda story: story["field"] == "Sport")
    assert [node.get("id") for column in brief_columns for node in column] == [
        f'brief-{story["id"]}' for story in briefs
    ], "Brief reading order differs from data with sport grouped last"

    boxes = list(text_boxes(page))
    clearances = []
    for story in stories:
        number = story["id"]
        headline = page.find(f".//svg:text[@id='headline-{number}']", SVG)
        assert headline is not None and visible_text(headline) == story["headline"], (
            f"Rendered headline differs from data for story {number}"
        )
        prefix = "brief" if story["tier"] == "brief" else "story"
        panel = page.find(f".//svg:g[@id='{prefix}-{number}']", SVG)
        source = panel.find(f"svg:text[@id='source-{number}']", SVG)
        assert source is not None and visible_text(source) == story["source"], f"Missing source for {number}"
        assert source.get("class") == "source-credit" and len(source) == 1, f"Invalid source for {number}"
        fact = panel.find(f"svg:text[@id='fact-{number}']", SVG)
        copy = visible_text(headline)
        if "fact" in story:
            assert fact is not None and visible_text(fact) == " ".join(story["fact"].split()), (
                f"Rendered fact differs from data for story {number}"
            )
            copy += " " + visible_text(fact)
        else:
            assert fact is None, f"Unexpected fact for story {number}"
        if story["tier"] == "brief":
            assert panel.find("svg:rect", SVG) is None, f"Brief {number} contains a status chip"
            tag = panel.find(f"svg:text[@id='brief-region-{number}']", SVG)
            assert tag is not None and visible_text(tag) == REGION_TAGS[story["region"]], (
                f"Incorrect region tag in brief {number}"
            )
            assert len(tag) == len(headline) == 1 and tag.get("font-weight") == "bold", (
                f"Brief {number} must have a bold region tag and single-line headline"
            )
            assert panel.findall("svg:text", SVG) == [tag, headline, source], f"Brief {number} has extra text"
            assert source.get("text-anchor") == "end" and source[0].get("y") == headline[0].get("y"), (
                f"Brief {number} must have a right-aligned source on the headline baseline"
            )
        else:
            clearances.append(validate_story_panel(story, panel, headline, fact, boxes))
            validate_text_spacing(panel)
        context = story.get("date_context")
        assert not context or context in copy, f"Date context was not rendered for story {number}"

    sizes = {"body": [], "source": []}
    for label in page.findall(".//svg:text", SVG):
        copy = visible_text(label)
        assert copy != "SATURDAY IN NUMBERS", "Removed numbers row is visible"
        assert not PREVIEW.search(copy), f"Preview wording in rendered text: {copy!r}"
        role = "source" if label.get("class") == "source-credit" else "body"
        minimum = 11 if role == "source" else 12.5
        for part in label.iter():
            if part is label or "font-size" in part.attrib:
                size = float(part.get("font-size", "0"))
                assert size >= minimum, f"Type below {minimum}px: {copy!r}"
                sizes[role].append(size)

    masthead = page.find("svg:text[@id='masthead-counts']", SVG)
    map_footer = page.find("svg:text[@id='region-counts']", SVG)
    region_counts = Counter(story["region"] for story in stories)
    region_count = len(region_counts)
    assert masthead is not None and map_footer is not None, "The masthead and map must both show the region count"
    masthead_regions = visible_text(masthead).split(" · ")[1]
    map_regions, *map_labels = visible_text(map_footer).split(" · ")
    assert masthead_regions == map_regions == f"{region_count} REGIONS", "Masthead and map region counts must match"
    assert map_labels == [f"{name} {region_counts[name]}" for name in REGIONS if region_counts[name]], (
        "Wrong map region breakdown"
    )
    assert visible_text(masthead) == f"{len(stories)} STORIES · {map_regions} · ALL TIMES UTC", "Wrong masthead counts"
    date = page.find("svg:text[@id='masthead-date']", SVG)
    assert date is not None and visible_text(date) == data["date"], "Wrong masthead date"
    deck = page.find("svg:text[@id='masthead-deck']", SVG)
    assert deck is not None, "Missing masthead deck"
    deck_copy = "12 dead across Ukraine · Gambians vote by marble · Fort Hood gunman executed · Bitcoin falls to $41,400"
    assert visible_text(deck) == deck_copy, "Wrong masthead deck"
    assert float(deck.get("font-size")) >= 17 and len(deck) == 1, "Masthead deck is too small or wrapped"
    for index, label in enumerate(TIMELINE, 1):
        node = page.find(f"svg:g[@id='timeline-{index}']", SVG)
        assert node is not None and visible_text(node) == label, f"Wrong rendered timeline entry {index}"
    date_check = page.find("svg:text[@id='date-check']", SVG)
    excluded = " · ".join(f'{item["text"]} ({item["true_date"]})' for item in data["excluded"])
    date_check_heading = page.find("svg:text[@id='date-check-heading']", SVG)
    assert date_check_heading is not None and visible_text(date_check_heading) == "5 DECEMBER CHECK"
    assert date_check is not None and len(date_check) == 1
    assert visible_text(date_check) == data["date_check"] + " " + excluded, "Wrong date-check copy"
    outcomes = page.find("svg:text[@id='outcomes']", SVG)
    assert outcomes is not None and len(outcomes) == 1 and visible_text(outcomes) == OUTCOMES, "Wrong outcomes line"
    assert float(outcomes.get("font-size")) >= 13, "Outcomes line is too small"
    assert not any(place in excluded for place in ("Kyiv", "Riyadh", "Fujian")), "Date check conflicts with a story"
    legend = page.findall("svg:g[@id='status-legend']/svg:text", SVG)
    assert len(legend) == 8 and all(len(node) == 1 for node in legend), "Incomplete or wrapped status legend"
    assert len({node[0].get("y") for node in legend}) == 1, "Status legend spans multiple rows"

    png_signature = b"\x89PNG\r\n\x1a\n"
    assert second[0].startswith(png_signature), "Entry is not a PNG"
    assert len(second[0]) <= MAX_BYTES and dimensions(entry) == (1024, 1024), "Invalid entry size"
    preview = HERE / "out/preview300.png"
    assert second[2].startswith(png_signature) and dimensions(preview) == (300, 300), "Invalid preview"
    with TemporaryDirectory() as directory:
        subprocess.run([sys.executable, str(ROOT / "main.py")], check=True,
                       env={**os.environ, "MAKEFUN_OUTPUT_DIR": directory})
        assert (Path(directory) / entry.name).read_bytes() == second[0], "main.py changed the entry bytes"
    print(f"Validated {len(stories)} stories, {len(expected)} pins and {region_count} regions.")
    print(f"Minimum illustrated headline clearance: {min(clearances):.2f}px.")
    if contexts:
        print("Date context for review: " + ", ".join(contexts))
    print(f'Preview lint found 0 hits. Minimum type is {min(sizes["body"]):g}px body and {min(sizes["source"]):g}px credits.')
    print(f"Both renders and the main.py copy matched. Entry: {len(second[0])} bytes at 1024×1024.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", default=DEFAULT_LAND, type=Path)
    validate(parser.parse_args().land)
