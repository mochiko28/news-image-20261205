"""Validate the story data, visible SVG labels and repeatable render outputs."""

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SVG = {"svg": "http://www.w3.org/2000/svg"}
STATUSES = {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"}
DEFAULT_LAND = Path("/work/.tmp/data/ne_110m_land.geojson")

sys.path.insert(0, str(ROOT))
from main import MAX_BYTES, dimensions


def output_bytes():
    return tuple(path.read_bytes() for path in (
        ROOT / "entry.png", HERE / "out/page.svg", HERE / "out/preview300.png",
    ))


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
    for story in illustrated:
        assert -90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180, "Invalid pin coordinates"
    for story in stories:
        if story["tier"] == "brief":
            assert all(story[key] is None for key in ("lat", "lon", "scene")), "Brief has pin data"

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
        numbers = Counter(node.get("id")[len(prefix):] for node in elements)
        assert numbers == expected, f"{prefix} labels do not match illustrated story numbers"
        for node in elements:
            number = node.get("id")[len(prefix):]
            assert any(label.text == number for label in node.findall(".//svg:tspan", SVG)), (
                f"Missing visible number in {node.get('id')}"
            )

    masthead = page.find("svg:text[@id='masthead-counts']", SVG)
    region_count = len({story["region"] for story in stories})
    assert masthead is not None and "".join(masthead.itertext()) == (
        f"The world's news in one day — {len(stories)} stories, {region_count} regions"
    ), "Visible masthead counts do not match the data"
    date = page.find("svg:text[@id='masthead-date']", SVG)
    assert date is not None and "".join(date.itertext()) == data["date"].upper(), "Wrong masthead date"

    png_signature = b"\x89PNG\r\n\x1a\n"
    assert second[0].startswith(png_signature), "Entry is not a PNG"
    assert len(second[0]) <= MAX_BYTES and dimensions(entry) == (1024, 1024), "Invalid entry size"
    preview = HERE / "out/preview300.png"
    assert second[2].startswith(png_signature) and dimensions(preview) == (300, 300), "Invalid preview"
    print(f"Validated {len(stories)} stories, {len(illustrated)} pins and {region_count} regions.")
    print(f"Both renders matched byte for byte. Entry: {len(second[0])} bytes at 1024×1024.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--land", default=DEFAULT_LAND, type=Path)
    validate(parser.parse_args().land)
