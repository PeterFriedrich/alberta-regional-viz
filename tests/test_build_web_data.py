"""src/build_web_data.py: the data guards in docs/SPEC_phase1.md §"Phase 4 build".

Fixture tests prove each check fires; the real-tree tests read the committed `web/data/`
and compare it with the committed inputs directly, not through the build.
"""
import csv
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
import build_web_data as bw  # noqa: E402

DATA, WEB_DATA = REPO / "data", REPO / "web" / "data"
YEARS = list(range(1997, 2026))
REGIONS = ("edmonton", "calgary")
NOTE = "equalized assessment; 2025 board membership applied to all years"
CAPPED = NOTE + "; capped (1998-1999 reports): not on the 2000+ basis"


def load(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# --- fixtures ------------------------------------------------------------------

def share_rows(core=None, ring=None):
    """One region's 29 rows: flat to 2015, then the core falls and the ring rises."""
    out = []
    for y in YEARS:
        c = (core or {}).get(y, 800 if y <= 2015 else 700)
        r = (ring or {}).get(y, 200 if y <= 2015 else 300)
        out.append({"region": "r", "taxation_year": str(y), "source": "pdf", "basis": "nr",
                    "core_value": str(c), "ring_value": str(r), "core_share": str(round(c / (c + r), 6)),
                    "n_members_found": "2", "n_members_expected": "2",
                    "basis_note": CAPPED if y < 1999 else NOTE})
    return out


def edit(rows, year, **kw):
    return [{**r, **kw} if r["taxation_year"] == str(year) else r for r in rows]


def feature(member, start=1997, end=2025, basis="year_line", side="ring"):
    return {"type": "Feature", "geometry": None, "properties": {
        "member_id": member, "side": side, "valid_from": start, "valid_to": end, "basis": basis}}


def ev(**kw):
    return {"date": "2019-01-01", "precision": "day", "region": "edmonton", "kind": "annexation",
            "title": "t", "source": "s", **kw}


def test_clean_share_rows_pass_and_mark_only_the_capped_years():
    rows = bw.nr_rows(share_rows(), "r")
    assert [r["taxation_year"] for r in rows if r["capped"]] == [1997, 1998]
    assert bw.caveat_figures(rows) == {"core_change": -0.125, "ring_change": 0.5}


@pytest.mark.parametrize("rows, msg", [
    (share_rows()[1:], "years"),
    (share_rows() + share_rows()[-1:], "years"),
    (edit(share_rows(), 1998, basis_note=NOTE), "capped"),
    (edit(share_rows(), 1999, basis_note=CAPPED), "capped"),
    (edit(share_rows(), 2010, n_members_found="1"), "members"),
    (edit(share_rows(), 2010, core_share="0.7"), "core_share"),
    (edit(share_rows(), 2010, basis_note="equalized assessment"), "membership"),
])
def test_each_share_check_fires(rows, msg):
    with pytest.raises(bw.BuildError, match=msg):
        bw.nr_rows(rows, "r")


@pytest.mark.parametrize("core, ring", [
    ({2025: 801}, {}),                                       # the core rose in dollars
    ({}, {2025: 199}),                                       # the ring fell in dollars
    ({y: 5000 for y in range(1997, 2015)}, {}),              # most of the fall came before 2015
])
def test_a_caveat_the_data_no_longer_supports_stops_the_build(core, ring):
    with pytest.raises(bw.BuildError, match="caveat"):
        bw.caveat_figures(bw.nr_rows(share_rows(core, ring), "r"))


GOOD = [feature("city", side="core"), feature("county", 1997, 2018), feature("county", 2019, 2025)]


def test_clean_boundaries_pass():
    bw.check_boundaries(GOOD, {"city", "county"}, ())
    bw.check_boundaries(GOOD + [feature("city", 1980, 1980, "snapshot", "core")], {"city", "county"}, (1980,))


@pytest.mark.parametrize("feats, snapshots, msg", [
    (GOOD[:2], (), "2019"),                                                      # county gone from 2019
    (GOOD + [feature("county", 2010, 2010)], (), "2010"),                        # two polygons in 2010
    (GOOD + [feature("stranger")], (), "1997"),                                  # not a member
    (GOOD, (1980,), "snapshots"),
    (GOOD + [feature("city", 1980, 1980, "snapshot")], (), "snapshots"),
])
def test_each_boundary_check_fires(feats, snapshots, msg):
    with pytest.raises(bw.BuildError, match=msg):
        bw.check_boundaries(feats, {"city", "county"}, snapshots)


def test_events_reach_their_panels_and_the_left_out_are_returned():
    a, b, c, d = ev(), ev(region="both", kind="planning", date="1995"), ev(region="calgary"), \
        ev(region="both", kind="funding", date="2024")
    panels, left_out = bw.split_events([a, b, c, d], REGIONS)
    assert panels == {"edmonton": [a, b], "calgary": [b, c]}
    assert left_out == [d]


@pytest.mark.parametrize("row, msg", [
    (ev(region="alberta"), "region"),
    (ev(date="2026-01-01"), "after"),       # no slider stop would ever show it
])
def test_an_event_no_panel_could_show_stops_the_build(row, msg):
    with pytest.raises(bw.BuildError, match=msg):
        bw.split_events([row], REGIONS)


# --- the committed files --------------------------------------------------------

@pytest.fixture(scope="module")
def panels():
    return json.loads((WEB_DATA / "panels.json").read_text(encoding="utf-8"))


def test_web_data_equals_a_fresh_build(tmp_path):
    assert bw.main(["--out", str(tmp_path)]) == 0
    fresh = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    committed = {p.name: p.read_bytes() for p in WEB_DATA.iterdir()}
    assert sorted(fresh) == sorted(committed)
    stale = [n for n in fresh if fresh[n] != committed[n]]
    assert not stale, f"rebuild with `python src/build_web_data.py`: {stale}"


@pytest.mark.parametrize("region", REGIONS)
def test_every_region_has_29_nr_rows_equal_to_the_share_series(panels, region):
    want = {int(r["taxation_year"]): r for r in load(DATA / "processed" / "core_ring_share.csv")
            if r["region"] == region and r["basis"] == "nr"}
    got = panels["regions"][region]["nr"]
    assert [r["taxation_year"] for r in got] == YEARS == sorted(want)
    for r in got:
        w = want[r["taxation_year"]]
        assert (r["core_value"], r["ring_value"]) == (int(w["core_value"]), int(w["ring_value"]))
        assert (r["core_share"], r["source"], r["basis_note"]) == (
            float(w["core_share"]), w["source"], w["basis_note"])
    assert [r["taxation_year"] for r in got if r["capped"]] == [1997, 1998]


@pytest.mark.parametrize("region", REGIONS)
def test_members_are_the_regions_table_core_first(panels, region):
    want = [{k: r[k] for k in ("muni_id", "name", "role")}
            for r in load(DATA / "regions.csv") if r["region"] == region]
    got = panels["regions"][region]["members"]
    assert sorted(got, key=str) == sorted(want, key=str)
    assert [m["role"] for m in got] == ["core"] + ["ring"] * (len(want) - 1)


@pytest.mark.parametrize("region, snapshots", [("edmonton", [1980, 1982]), ("calgary", [])])
def test_each_stop_selects_the_right_polygons(panels, region, snapshots):
    members = sorted(m["muni_id"] for m in panels["regions"][region]["members"])
    feats = [f["properties"] for f in
             json.loads((WEB_DATA / f"boundaries_{region}.json").read_text())["features"]]
    for y in YEARS:
        hits = [p["member_id"] for p in feats
                if p["basis"] == "year_line" and p["valid_from"] <= y <= p["valid_to"]]
        assert sorted(hits) == members, y
    assert sorted(p["valid_from"] for p in feats if p["basis"] == "snapshot") == snapshots


def test_every_event_is_in_its_panel_or_named_as_left_out(panels, tmp_path, monkeypatch):
    rows = load(DATA / "events.csv")
    for region in REGIONS:
        want = [r for r in rows if r["region"] in (region, "both") and r["kind"] != "funding"]
        assert panels["regions"][region]["events"] == want
    logged = []
    monkeypatch.setattr(bw, "event", lambda log, msg, **fields: logged.append({"msg": msg, **fields}))
    bw.main(["--out", str(tmp_path)])
    left_out = [e for e in logged if e["msg"] == "events left out"]
    funding = [r["title"] for r in rows if r["kind"] == "funding"]
    assert [(e["count"], e["titles"]) for e in left_out] == [(len(funding), funding)]
