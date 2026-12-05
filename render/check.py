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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = {"svg": "http://www.w3.org/2000/svg"}
STATUSES = {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"}
DEFAULT_LAND = Path("/work/.tmp/data/ne_110m_land.geojson")
TIME = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
EARLIER = re.compile(r"\bFriday\b|\b4 Dec\b", re.IGNORECASE)
ISSUE_DATE = re.compile(r"\b0?5\s+Dec(?:ember)?\b|\bDec(?:ember)?\s+0?5\b|\b2026-12-05\b", re.IGNORECASE)

sys.path.insert(0, str(ROOT))
from main import MAX_BYTES, dimensions


def output_bytes():
    return tuple(path.read_bytes() for path in (
        ROOT / "entry.png", HERE / "out/page.svg", HERE / "out/preview300.png",
    ))


def story_text(story):
    fact = story["fact"]
    return " ".join([story["headline"], *([fact] if isinstance(fact, str) else fact)])


def validate(land):
    data = json.loads((HERE / "stories.json").read_text(encoding="utf-8"))
    stories = data["stories"]
    ids = [story["id"] for story in stories]
    assert data["date"] == "Saturday 5 December 2026", "Incorrect issue date"
    assert all(story["date"] == "2026-12-05" for story in stories), "A story has the wrong date"
    assert all(type(number) is int and number > 0 for number in ids), "Invalid story number"
    assert len(set(ids)) == len(ids), "Duplicate story numbers"
    assert {story["status"] for story in stories} <= STATUSES, "Unknown story status"

    illustrated = [story for story in stories if story["tier"] != "brief"]
    expected = Counter(str(story["id"]) for story in illustrated)
    stories_by_id = {story["id"]: story for story in stories}
    contexts = []
    for story in stories:
        number = story["id"]
        if story["tier"] != "brief" or "lat" in story or "lon" in story:
            assert -90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180, f"Invalid coordinates for {number}"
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
        assert item["display"] and item["figure"].startswith(item["display"]), "Displayed figure differs from copy"
    times = [item["utc"] for item in data["timeline"]]
    assert 6 <= len(times) <= 8, "Expected six to eight timeline entries"
    assert all(re.fullmatch(TIME, value) for value in times), "Timeline times must be valid HH:MM UTC"
    assert times == sorted(set(times)), "Timeline must be chronological with distinct times"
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
    pin_circles = [page.find(f".//svg:g[@id='pin-{number}']/svg:circle", SVG) for number in expected]
    for a, b in combinations(pin_circles, 2):
        center_a, center_b = ((float(pin.get("cx")), float(pin.get("cy"))) for pin in (a, b))
        radius = sum(float(pin.get("r")) + float(pin.get("stroke-width")) / 2 for pin in (a, b))
        assert math.dist(center_a, center_b) >= radius, "Map pins overlap"

    for story in stories:
        number = story["id"]
        headline = page.find(f".//svg:text[@id='headline-{number}']", SVG)
        assert headline is not None and " ".join(headline.itertext()) == story["headline"], (
            f"Rendered headline differs from data for story {number}"
        )
        prefix = "brief" if story["tier"] == "brief" else "story"
        panel = page.find(f".//svg:g[@id='{prefix}-{number}']", SVG)
        labels = {" ".join(node.itertext()): node for node in panel.findall("svg:text", SVG)}
        assert story["source"] in labels, f"Missing source for story {number}"
        if story["tier"] == "brief":
            kicker = panel.find("svg:text", SVG)
            assert "".join(kicker.itertext()) == f'{story["place"]} · {story["field"]}'.upper(), (
                f"Incorrect brief kicker for story {number}"
            )
            status = labels[story["status"]]
            assert status.find("svg:tspan", SVG).get("y") == headline.find("svg:tspan", SVG).get("y"), (
                f"Status is off the headline row for story {number}"
            )
            if time_prefix := story.get("utc_prefix"):
                assert f'{time_prefix} {story["utc"]} UTC' in labels, f"Missing visible UTC time for story {number}"
        else:
            assert float(headline.get("font-size")) >= 17, f"Illustrated headline too small for story {number}"
        why = labels.get("WHY IT MATTERS:")
        if story["tier"] == "lead" and story.get("why"):
            assert why is not None and why.get("font-weight") == "bold" and story["why"] in labels, (
                f"Missing why-it-matters line for story {number}"
            )
        else:
            assert why is None, f"Unexpected why-it-matters line for story {number}"
        rendered_copy = " ".join(label.text for label in panel.findall(".//svg:tspan", SVG))
        context = story.get("date_context")
        assert not context or context in rendered_copy, f"Date context was not rendered for story {number}"
        for item in numbers:
            if item["story_id"] == number:
                assert item["figure"] in rendered_copy, f"Linked figure was not rendered for story {number}"
    assert all(float(node.get("font-size")) >= 11 for node in page.findall(".//svg:text", SVG)), (
        "Type below the 11px minimum"
    )

    masthead = page.find("svg:text[@id='masthead-counts']", SVG)
    region_count = len({story["region"] for story in stories})
    assert masthead is not None and "".join(masthead.itertext()) == (
        f"{len(stories)} STORIES · {region_count} REGIONS · ALL TIMES UTC"
    ), "Visible masthead counts do not match the data"
    date = page.find("svg:text[@id='masthead-date']", SVG)
    assert date is not None and "".join(date.itertext()) == data["date"], "Wrong masthead date"
    for stat in numbers:
        figure = page.find(f".//svg:text[@id='figure-{stat['story_id']}']", SVG)
        assert figure is not None and "".join(figure.itertext()) == stat["display"], "Wrong displayed figure"

    png_signature = b"\x89PNG\r\n\x1a\n"
    assert second[0].startswith(png_signature), "Entry is not a PNG"
    assert len(second[0]) <= MAX_BYTES and dimensions(entry) == (1024, 1024), "Invalid entry size"
    preview = HERE / "out/preview300.png"
    assert second[2].startswith(png_signature) and dimensions(preview) == (300, 300), "Invalid preview"
    with TemporaryDirectory() as directory:
        subprocess.run([sys.executable, str(ROOT / "main.py")], check=True,
                       env={**os.environ, "MAKEFUN_OUTPUT_DIR": directory})
        assert (Path(directory) / entry.name).read_bytes() == second[0], "main.py changed the entry bytes"
    print(f"Validated {len(stories)} stories, {len(illustrated)} pins and {region_count} regions.")
    print("Date context for review: " + ", ".join(contexts))
    print(f"Both renders and the main.py copy matched. Entry: {len(second[0])} bytes at 1024×1024.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", default=DEFAULT_LAND, type=Path)
    validate(parser.parse_args().land)
