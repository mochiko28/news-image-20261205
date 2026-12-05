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

from build import DIGEST_REGIONS, DIGEST_SLOTS, v5_stories, v5_story_copy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = {"svg": "http://www.w3.org/2000/svg"}
STATUSES = {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"}
REGIONS = ("Europe", "Africa", "Middle East", "Asia", "Americas", "Oceania", "Global")
DEFAULT_LAND = Path("/work/.tmp/data/ne_110m_land.geojson")
TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
EARLIER = re.compile(r"\bFriday\b|\b4 Dec\b", re.IGNORECASE)
ISSUE_DATE = re.compile(r"\b0?5\s+Dec(?:ember)?\b|\bDec(?:ember)?\s+0?5\b|\b2026-12-05\b", re.IGNORECASE)
PREVIEW = re.compile(r"\b(?:today|set\s+(?:for|to)|expected|scheduled|slated|to\s+hold)\b|\bwill(?=\s)",
                     re.IGNORECASE)
FIGURE = re.compile(r"\$?\d+(?:[,:.]\d+)*\+?")
TIMELINE = (
    "03:00 Nuclear plant repair truce",
    "04:16 Waltz named",
    "04:39 Riyadh missile downed",
    "08:00 Gambia polls open",
    "13:05 Bitcoin hits $41,400",
    "14:00 Rome march",
    "17:00 Gambia polls close",
    "19:00 Fort Hood execution set",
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


def rebuild(mode, land=None):
    entry = ROOT / "entry.png"
    original = entry.read_bytes() if entry.exists() else None
    command = [sys.executable, str(HERE / "build.py"), "--mode", mode]
    if land is not None:
        command.extend(("--land", str(land)))
    subprocess.run(command, check=True)
    first = output_bytes()
    subprocess.run(command, check=True)
    second = output_bytes()
    assert first == second, "Two builds produced different output bytes"
    if original is not None:
        assert original == second[0], "Existing entry.png did not match the rebuild"
    return second


def validate_output(outputs):
    entry = ROOT / "entry.png"
    png, _, preview = outputs
    png_signature = b"\x89PNG\r\n\x1a\n"
    assert png.startswith(png_signature), "Entry is not a PNG"
    assert len(png) <= MAX_BYTES and dimensions(entry) == (1024, 1024), "Invalid entry size"
    assert preview.startswith(png_signature) and dimensions(HERE / "out/preview300.png") == (300, 300), (
        "Invalid preview"
    )
    with TemporaryDirectory() as directory:
        subprocess.run([sys.executable, str(ROOT / "main.py")], check=True,
                       env={**os.environ, "MAKEFUN_OUTPUT_DIR": directory})
        assert (Path(directory) / entry.name).read_bytes() == png, "main.py changed the entry bytes"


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
    assert 12 <= len(briefs) <= 14 and len(stories) == len(leads + cards + briefs), "Incorrect story tiers"
    assert len({story["scene"] for story in cards}) == len(cards), "Card scenes must be distinct"
    assert not any("Fujian" in story_text(story) for story in stories), "Fujian belongs in the date check"
    expected = Counter(str(story["id"]) for story in leads + cards)
    stories_by_id = {story["id"]: story for story in stories}
    contexts = []
    for story in stories:
        number = story["id"]
        has_location = "lat" in story or "lon" in story
        if story["region"] == "Global":
            assert not has_location, f"Global story {number} has a local map location"
        elif story["tier"] != "brief" or has_location:
            assert -90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180, f"Invalid coordinates for {number}"
        assert ("fact" in story) == (story["tier"] != "brief"), f"Unexpected fact field for {number}"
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

    numbers = data["numbers"]
    assert len(numbers) == 6 and len({item["figure"] for item in numbers}) == 6, "Expected six unique figures"
    for item in numbers:
        number = item["story_id"]
        assert number in stories_by_id, f"Unknown story linked to figure: {number}"
        assert item["figure"] and item["figure"] in story_text(stories_by_id[number]), (
            f'Figure {item["figure"]!r} is missing from linked story {number}'
        )
        assert item["display"] == item["figure"].split(maxsplit=1)[0], "Displayed figure differs from copy"
    assert tuple(f'{item["utc"]} {item["label"]}' for item in data["timeline"]) == TIMELINE, "Wrong timeline copy"
    for item in data["excluded"]:
        true_date = item.get("true_date", "").strip()
        assert true_date and not ISSUE_DATE.search(true_date), f'Incorrect true date for {item["text"]}'

    second = rebuild("v4", land)
    page = ElementTree.fromstring(second[1])
    assert page.find("svg:text[@id='region-counts']", SVG) is not None, "Missing map region counts"
    region_counts = Counter(story["region"] for story in stories)
    region_labels = " · ".join(f"{region} {region_counts[region]}" for region in REGIONS if region_counts[region])
    assert visible_text(page.find("svg:text[@id='region-counts']", SVG)) == region_labels, "Wrong map region counts"
    for prefix in ("pin-", "story-"):
        elements = [node for node in page.iter() if node.get("id", "").startswith(prefix)]
        visible_ids = Counter(node.get("id")[len(prefix):] for node in elements)
        assert visible_ids == expected, f"{prefix} labels do not match illustrated story numbers"
        for node in elements:
            number = node.get("id")[len(prefix):]
            assert any(label.text == number for label in node.findall(".//svg:tspan", SVG)), (
                f"Missing visible number in {node.get('id')}"
            )
    pin_circles = [page.find(f".//svg:g[@id='pin-{number}']/svg:circle", SVG) for number in expected]
    for a, b in combinations(pin_circles, 2):
        center_a, center_b = ((float(pin.get("cx")), float(pin.get("cy"))) for pin in (a, b))
        radius = sum(float(pin.get("r")) + float(pin.get("stroke-width")) / 2 for pin in (a, b))
        assert math.dist(center_a, center_b) >= radius, "Map pins overlap"
    for story in cards:
        if story["region"] == "Middle East" and story["field"] in {"Gulf", "Diplomacy", "Shipping", "Sport"}:
            number = story["id"]
            leader = page.find(f"svg:g[@id='leader-{number}']/svg:path", SVG)
            pin = page.find(f"svg:g[@id='pin-{number}']/svg:circle", SVG)
            assert leader is not None and leader.get("d").endswith(f'L{pin.get("cx")} {pin.get("cy")}'), (
                f"Missing leader line to Gulf pin {number}"
            )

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

    for story in stories:
        number = story["id"]
        headline = page.find(f".//svg:text[@id='headline-{number}']", SVG)
        assert headline is not None and visible_text(headline) == story["headline"], (
            f"Rendered headline differs from data for story {number}"
        )
        prefix = "brief" if story["tier"] == "brief" else "story"
        panel = page.find(f".//svg:g[@id='{prefix}-{number}']", SVG)
        labels = panel.findall("svg:text", SVG)
        expected_kicker = " · ".join(filter(None, (story["place"], story["field"]))).upper()
        rendered_labels = [visible_text(node) for node in labels]
        assert story["source"] in rendered_labels, f"Missing source for story {number}"
        assert expected_kicker in rendered_labels, f"Missing kicker for story {number}"
        copy = visible_text(headline)
        if story["tier"] == "brief":
            assert rendered_labels == [expected_kicker, story["headline"], story["source"]], (
                f"Brief {number} needs a kicker, headline and source"
            )
            assert all(float(node.get("font-size")) >= 12 and len(node) == 1 for node in labels), (
                f"Brief {number} has small or wrapped text"
            )
            assert len({node[0].get("y") for node in labels}) == 1, f"Brief {number} spans multiple rows"
            assert panel.find("svg:rect", SVG) is None, f"Brief {number} contains a status chip"
        else:
            assert float(headline.get("font-size")) >= 19, f"Illustrated headline too small for story {number}"
            assert len(headline) <= 2, f"Illustrated headline exceeds two lines for story {number}"
            assert story["status"] in rendered_labels, f"Missing status for story {number}"
            fact = panel.find(f"svg:text[@id='fact-{number}']", SVG)
            assert fact is not None and visible_text(fact) == " ".join(story["fact"].split()), (
                f"Rendered fact differs from data for story {number}"
            )
            if story["tier"] == "card":
                assert float(fact.get("font-size")) >= 12 and len(fact) <= 2, f"Invalid card fact for story {number}"
                scene = panel.find("svg:svg", SVG)
                assert float(scene.get("width")) > 190 and float(scene.get("height")) > 31, (
                    f"Card scene too small for story {number}"
                )
            copy += " " + visible_text(fact)
        context = story.get("date_context")
        assert not context or context in copy, f"Date context was not rendered for story {number}"
        for item in numbers:
            if item["story_id"] == number:
                assert item["figure"] in copy, f"Linked figure was not rendered for story {number}"
    assert all(float(node.get("font-size")) >= 11.5 for node in page.findall(".//svg:text", SVG)), (
        "Type below the 11.5px minimum"
    )

    masthead = page.find("svg:text[@id='masthead-counts']", SVG)
    region_count = len(set(region_counts) - {"Global"})
    assert masthead is not None and visible_text(masthead) == (
        f"{len(stories)} STORIES · {region_count} REGIONS · ALL TIMES UTC"
    ), "Visible masthead counts do not match the data"
    date = page.find("svg:text[@id='masthead-date']", SVG)
    assert date is not None and visible_text(date) == data["date"], "Wrong masthead date"
    deck = page.find("svg:text[@id='masthead-deck']", SVG)
    assert deck is not None, "Missing masthead deck"
    deck_copy = "Kyiv barrage · Gambia votes · Houthi missiles · Bitcoin slump — all dated 5 Dec"
    assert visible_text(deck) == deck_copy, "Wrong masthead deck"
    assert float(deck.get("font-size")) >= 17 and len(deck) == 1, "Masthead deck is too small or wrapped"
    for index, label in enumerate(TIMELINE, 1):
        node = page.find(f"svg:g[@id='timeline-{index}']", SVG)
        assert node is not None and visible_text(node) == label, f"Wrong rendered timeline entry {index}"
    date_check = page.find("svg:text[@id='date-check']", SVG)
    excluded = " · ".join(f'{item["text"]} ({item["true_date"]})' for item in data["excluded"])
    assert date_check is not None and visible_text(date_check) == excluded, "Wrong date-check copy"
    assert "Fujian tunnel fire (began late 4 Dec)" in excluded, "Fujian date-check entry is missing"
    legend = page.findall("svg:g[@id='status-legend']/svg:text", SVG)
    assert len(legend) == 8 and all(len(node) == 1 for node in legend), "Incomplete or wrapped status legend"
    assert len({node[0].get("y") for node in legend}) == 1, "Status legend spans multiple rows"
    note = page.find("svg:text[@id='judge-note']", SVG)
    assert note is not None and visible_text(note) == data["note"], "Wrong judge note"
    assert float(note.get("font-size")) >= 12, "Judge note is too small"
    for index, stat in enumerate(numbers, 1):
        tile = page.find(f"svg:g[@id='number-{index}']", SVG)
        assert tile is not None and visible_text(tile) == " ".join([stat["display"], *stat["caption"]]), (
            f"Numbers tile {index} differs from its verbatim copy"
        )
        reference = page.find(f"svg:text[@id='number-ref-{index}']", SVG)
        assert reference is not None and visible_text(reference) == str(stat["story_id"]), "Wrong figure reference"
    reko_diq = page.find("svg:g[@id='number-6']", SVG)
    assert numbers[-1]["story_id"] == 10 and visible_text(reko_diq) == "950+ Rescued at Reko Diq mine", (
        "Reko Diq tile must link to story 10 and use the required wording"
    )

    validate_output(second)
    print(f"Validated {len(stories)} stories, {len(expected)} pins and {region_count} regions.")
    print("Date context for review: " + ", ".join(contexts))
    print(f"Both renders and the main.py copy matched. Entry: {len(second[0])} bytes at 1024×1024.")


def lint_v5(stories):
    allowed_hits = set()
    errors = []
    for story in stories:
        for field in ("headline", "fact", "v5_headline", "v5_fact", "digest_headline"):
            for hit in PREVIEW.finditer(story.get(field, "")):
                word = " ".join(hit[0].lower().split())
                label = field.removeprefix("v5_").removeprefix("digest_")
                entry = f'#{story["id"]} {label} "{word}"'
                if story["id"] == 4 and story["tier"] == "card" and word in {"set for", "set to"}:
                    allowed_hits.add(entry)
                else:
                    errors.append(entry)
    assert not errors, "Preview language: " + ", ".join(errors)
    return sorted(allowed_hits)


def validate_v5():
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    stories = data["stories"]
    stories_by_id = {story["id"]: story for story in stories}
    assert data["date"] == "Saturday 5 December 2026", "Incorrect issue date"
    assert all(story["date"] == "2026-12-05" for story in stories), "A story has the wrong date"
    assert len(stories_by_id) == len(stories), "Duplicate story numbers"
    assert all(type(number) is int and number > 0 for number in stories_by_id), "Invalid story number"
    assert {story["status"] for story in stories} <= STATUSES, "Unknown story status"
    leads, cards, digest = v5_stories(stories)
    assert [story["id"] for story in leads] == [1, 2, 3], "Incorrect lead stories"
    assert [story["id"] for story in cards] == [4, 5, 6, 7, 8, 9], "Incorrect medium stories"
    lint_hits = lint_v5(stories)

    deck = data["v5"]["deck"]
    timeline = data["v5"]["timeline"]
    assert [item["story_id"] for item in deck] == [1, 2, 3, 7], "Incorrect deck stories"
    assert len(timeline) == 6, "Expected six UTC events"
    times = [item["utc"] for item in timeline]
    assert times == sorted(set(times)), "UTC events must be chronological and distinct"
    for item in deck + timeline:
        story = stories_by_id[item["story_id"]]
        copy = " ".join(story.get(field, "") for field in ("headline", "fact", "v5_headline", "v5_fact"))
        assert set(FIGURE.findall(item["label"])) <= set(FIGURE.findall(copy)), (
            f'Figure in {item["label"]!r} is missing verbatim from story {story["id"]}'
        )
        assert not PREVIEW.search(item["label"]), f'Preview language in {item["label"]!r}'
        if "utc" in item:
            assert re.fullmatch(TIME, item["utc"]) and item["utc"] in (story["utc"] or "").split("–"), (
                f'UTC time {item["utc"]} is missing from story {story["id"]}'
            )

    outputs = rebuild("v5")
    page = ElementTree.fromstring(outputs[1])
    labels = page.findall(".//svg:text", SVG)
    exceptions = {"masthead-overline", "masthead-counts"}
    for node in labels:
        floor = 13 if node.get("id") in exceptions else 13.5
        for part in node.iter():
            if part is node or "font-size" in part.attrib:
                assert float(part.get("font-size", "0")) >= floor, f"Type below {floor}px: {visible_text(part)!r}"
    by_id = {node.get("id"): node for node in labels if node.get("id")}

    def check_label(element_id, copy, *, minimum, maximum=None, lines=(1,)):
        node = by_id[element_id]
        assert visible_text(node) == " ".join(copy.split()), f"Incorrect copy at {element_id}"
        size = float(node.get("font-size"))
        assert size >= minimum and (maximum is None or size <= maximum), f"Invalid size at {element_id}"
        assert len(node) in lines, f"Invalid line count at {element_id}"

    check_label("masthead-overline", "WORLD NEWS · THE DAY IN FULL", minimum=13)
    check_label("masthead-counts", f"{len(stories)} stories · {len(DIGEST_REGIONS)} regions · times UTC", minimum=13)
    check_label("masthead-date", data["date"], minimum=56)
    assert by_id["masthead-date"].get("font-family") == "FreeSerif", "Masthead date must use a serif"
    assert by_id["masthead-date"].get("font-weight") == "bold", "Masthead date must be bold"
    check_label("masthead-deck", " · ".join(item["label"] for item in deck), minimum=17)
    rendered_timeline = page.findall("svg:g[@id='utc-bar']/svg:g", SVG)
    assert len(rendered_timeline) == len(timeline), "Incorrect number of UTC labels"
    for group, item in zip(rendered_timeline, timeline):
        assert visible_text(group) == f'{item["utc"]} {item["label"]}', "Incorrect rendered UTC copy"
        assert all(float(node.get("font-size")) >= 14 for node in group.findall("svg:text", SVG)), (
            "UTC label is too small"
        )

    for story in leads + cards:
        number = story["id"]
        lead = story["tier"] == "lead"
        check_label(f"headline-{number}", v5_story_copy(story, "headline"),
                    minimum=24 if lead else 16, lines=(1, 2))
        check_label(f"fact-{number}", v5_story_copy(story, "fact"),
                    minimum=14.5 if lead else 13.5, lines=(2, 3) if lead else (1,))
        tags = {"CLAIM", "REPORTED", "EST.", "CONFIRMED", "OFFICIAL"}
        panel = page.find(f"svg:g[@id='story-{number}']", SVG)
        panel_tags = {visible_text(node) for node in panel.findall("svg:text", SVG)} & tags
        status = story["status"]
        expected_tag = status if status in {"CLAIM", "REPORTED"} else (None if lead else story.get("v5_tag"))
        assert panel_tags == ({expected_tag} if expected_tag else set()), f"Incorrect status for story {number}"
        if lead:
            check_label(f"lead-number-{number}", f"{number:02}", minimum=24)
            check_label(f"source-{number}", story["source"], minimum=13.5)

    boxes = page.findall("svg:g[@id='regional-digest']/svg:g", SVG)
    assert len(boxes) == len(DIGEST_REGIONS), "Incorrect digest box count"
    for box, (region, items) in zip(boxes, digest.items()):
        box_labels = box.findall("svg:text", SVG)
        assert len(box_labels) == len(items) + 1, f"Wrong number of digest items for {region}"
        assert visible_text(box_labels[0]) == region, f"Wrong digest heading for {region}"
        for story in items:
            check_label(f'headline-{story["id"]}', story.get("digest_headline", story["headline"]), minimum=13.5)
    check_label("verification", data["verification"], minimum=14.5, maximum=15.5, lines=(1, 2, 3, 4))
    validate_output(outputs)
    print(f"Both builds and the main.py copy matched. Entry: {len(outputs[0])} bytes at 1024×1024.")
    for region, items in digest.items():
        print(f"{region} — {len(items)} used, {DIGEST_SLOTS - len(items)} empty")
    print("Lint hits (allowed Fort Hood exception): " + (", ".join(lint_hits) or "none"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("v4", "v5"), help="layout mode (default: v5, or v4 with --land)")
    parser.add_argument("--land", type=Path, help="land GeoJSON FeatureCollection for v4")
    args = parser.parse_args()
    mode = args.mode or ("v4" if args.land is not None else "v5")
    if mode == "v4":
        validate(args.land or DEFAULT_LAND)
    else:
        validate_v5()
