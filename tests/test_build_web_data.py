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


def assessment(drop=(), **values):
    """share_rows() by member: a (left out of the CMA) and b make up the ring."""
    out = []
    for r in share_rows():
        y, ring = int(r["taxation_year"]), int(r["ring_value"])
        a = values.get("a", {}).get(y, 10)
        cls = "nr_incl_railway" if y < 2004 else "nr"
        for muni, role, v in (("city", "core", r["core_value"]), ("a", "ring", a), ("b", "ring", ring - a)):
            if (muni, y) not in drop:
                out.append({"muni_id": muni, "role": role, "taxation_year": str(y), "class": cls, "value": str(v)})
        out.append({"muni_id": "a", "role": "ring", "taxation_year": str(y), "class": "nr_linear", "value": "9"})
    return out


def test_cma_figures_drop_the_left_out_members_from_the_ring():
    got = bw.cma_figures(bw.nr_rows(share_rows(), "r"), assessment(a={1998: 5, 2025: 20}), ("a",))
    # Lift: least in 2016 (700/1000 -> 700/990), most in 2025 (700/980). The capped
    # 1998 (800/995) would be lower still and must not count.
    assert got == {"leaves_out": ["a"], "lift_min": 0.007071, "lift_max": 0.014286,
                   "fall_board": 0.1, "fall_cma": 0.093795}


@pytest.mark.parametrize("rows, leaves_out, msg", [
    (assessment(drop={("b", 2010)}), ("a",), "sum to"),                 # the two files disagree
    (assessment(), ("a", "zz"), "no value"),                            # a member with no rows
    (assessment(a={2010: 0}), ("a",), "higher in every year"),
    (assessment(a={2025: 300}), ("a",), "same fall"),
])
def test_each_cma_check_fires(rows, leaves_out, msg):
    with pytest.raises(bw.BuildError, match=f"cma.*{msg}"):
        bw.cma_figures(bw.nr_rows(share_rows(), "r"), rows, leaves_out)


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


def test_cma_figures_equal_the_member_file(panels):
    """Calgary's note, recomputed from the committed member file; Edmonton has none."""
    out = {"foothills", "okotoks", "high_river"}
    core, ring, cut = {}, {}, {}
    for r in load(DATA / "processed" / "member_assessment.csv"):
        if r["region"] == "calgary" and r["class"] in ("nr", "nr_incl_railway"):
            y, v = int(r["taxation_year"]), int(r["value"])
            side = core if r["role"] == "core" else ring
            side[y] = side.get(y, 0) + v
            cut[y] = cut.get(y, 0) + (v if r["muni_id"] in out else 0)
    board = {y: core[y] / (core[y] + ring[y]) for y in YEARS[2:]}
    cma = {y: core[y] / (core[y] + ring[y] - cut[y]) for y in YEARS[2:]}
    lift = [cma[y] - board[y] for y in YEARS[2:]]
    got = panels["regions"]["calgary"]["cma"]
    assert set(got.pop("leaves_out")) == out
    assert got == pytest.approx({"lift_min": min(lift), "lift_max": max(lift),
                                 "fall_board": board[1999] - board[2025],
                                 "fall_cma": cma[1999] - cma[2025]}, abs=1e-6)
    assert "cma" not in panels["regions"]["edmonton"]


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
