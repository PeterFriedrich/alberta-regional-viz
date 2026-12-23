"""The map page (docs/SPEC_phase1.md §"Phase 4 build"): what each slider stop shows, and
the text the page must carry.

`web/model.js` holds the page's logic without a DOM, so Node can run it here. Node is
required, not skipped: the merge gate's runner has it. `web/app.js` (drawing) is not
covered by this file.
"""
import csv
import html
import json
import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
WEB = REPO / "web"
REGIONS = ("edmonton", "calgary")
YEARS = list(range(1997, 2026))
STOPS = ["before", *YEARS]

RUN = """
const fs = require("fs"), m = require("./model.js");
const read = (n) => JSON.parse(fs.readFileSync(`data/${n}.json`));
const panels = read("panels"), out = {stops: m.stops(panels), figures: m.figures(panels), regions: {}};
out.names = out.stops.map((s) => m.stopName(panels, s));
for (const r of ["edmonton", "calgary"]) {
  const features = read(`boundaries_${r}`).features;
  out.regions[r] = out.stops.map((s) => ({
    polygons: m.featuresAt(features, s).map((f) => [f.properties.member_id, f.properties.valid_from]),
    events: m.eventsAt(panels, r, s).map((e) => [m.eventDate(e), e.title]),
    share: (m.rowAt(panels, r, s) || {}).core_share ?? null,
  }));
}
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def page():
    done = subprocess.run(["node", "-e", RUN], cwd=WEB, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


@pytest.fixture(scope="module")
def index():
    return (WEB / "index.html").read_text(encoding="utf-8")


def load(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def visible(markup, figures=None):
    """The markup's text, with each data-fig span holding its figure."""
    markup = re.sub(r'<span data-fig="([^"]+)"></span>',
                    lambda m: figures[m.group(1)] if figures else "", markup)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", markup))).strip()


def element(index, id_):
    found = re.findall(rf'<p id="{id_}">(.*?)</p>', index, re.S)
    assert len(found) == 1, f"{len(found)} elements with id {id_}"
    return found[0]


def spec_quote(starts):
    """A blockquote of the SPEC as one line, with the page's typographic apostrophes."""
    spec = (REPO / "docs/SPEC_phase1.md").read_text(encoding="utf-8")
    quotes = [re.sub(r"\s*\n\s*> ?", " ", q).strip()
              for q in re.findall(r"^ *> (.*(?:\n *> .*)*)", spec, re.M)]
    found = [q for q in quotes if q.startswith(starts)]
    assert len(found) == 1, f"{len(found)} SPEC quotes start with {starts!r}"
    return found[0].replace("'", "’")


def test_the_slider_stops(page):
    assert page["stops"] == STOPS
    assert page["names"] == ["Before 1997", *map(str, YEARS)]


@pytest.mark.parametrize("region, before", [
    ("edmonton", [["edmonton", 1980], ["edmonton", 1982]]), ("calgary", [])])
def test_each_stop_shows_its_polygons_and_share(page, region, before):
    members = sorted(r["muni_id"] for r in load(REPO / "data/regions.csv") if r["region"] == region)
    share = {int(r["taxation_year"]): float(r["core_share"])
             for r in load(REPO / "data/processed/core_ring_share.csv")
             if r["region"] == region and r["basis"] == "nr"}
    first, *years = page["regions"][region]
    assert sorted(first["polygons"]) == before and first["share"] is None
    for year, got in zip(YEARS, years, strict=True):
        assert sorted(m for m, _ in got["polygons"]) == members, year
        assert all(start <= year for _, start in got["polygons"]), year
        assert got["share"] == share[year], year


@pytest.mark.parametrize("region", REGIONS)
def test_each_event_is_listed_once_at_its_own_stop(page, region):
    want = [("before" if int(r["date"][:4]) < 1997 else int(r["date"][:4]), r["title"])
            for r in load(REPO / "data/events.csv")
            if r["region"] in (region, "both") and r["kind"] != "funding"]
    got = [(stop, title) for stop, at in zip(STOPS, page["regions"][region], strict=True)
           for _, title in at["events"]]
    assert sorted(got, key=str) == sorted(want, key=str)


def test_event_dates_keep_their_sources_precision(page):
    dates = {title: d for at in page["regions"]["edmonton"] for d, title in at["events"]}
    by_start = {k[:30]: v for k, v in dates.items()}
    assert by_start["Edmonton applies to the Local "] == "March 1979"
    assert by_start["Regional planning commissions "] == "1995"
    assert by_start["Edmonton annexes land from Led"] == "January 1, 2019"


@pytest.mark.parametrize("id_, starts", [
    ("caveat", "Share of assessed value"), ("cma-note", "Calgary's StatCan CMA")])
def test_the_page_carries_the_specs_text_with_computed_figures(page, index, id_, starts):
    assert visible(element(index, id_), page["figures"]) == spec_quote(starts)


def test_the_page_states_its_membership_basis(index):
    assert "2025 board membership applied to all years" in visible(element(index, "basis"))


def test_no_figure_is_typed_into_the_page(index):
    """Numbers come from panels.json. The two dates allowed are facts about the method."""
    main = visible(re.search(r"<main>.*</main>", index, re.S).group(0))
    for allowed in ("2025 board membership", "as of 2025"):
        assert main.count(allowed) == 1
        main = main.replace(allowed, "")
    assert re.findall(r"\d[\d.,]*", main) == []


def test_every_figure_has_a_place_and_every_place_a_figure(page, index):
    assert set(re.findall(r'data-fig="([^"]+)"', index)) == set(page["figures"])
