"""src/build_boundaries.py: the guards in docs/SPEC_phase1.md §"Phase 3".

Fixture tests prove each check fires; the real-tree tests read the committed
`data/boundary_pieces.csv` and `data/processed/boundaries_*.geojson`.
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

import pytest
import shapely
from shapely import box
from shapely.geometry import shape

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import build_boundaries as bb  # noqa: E402

DATA = bb.REPO / "data"
OUT = DATA / "processed"
YEARS = range(bb.FIRST_YEAR, bb.LAST_YEAR + 1)


# --- fixtures ------------------------------------------------------------------

def piece(key="p1", kind="annex", year=2010, member="county", geom=None, **kw):
    return {"region": "r", "layer_key": key, "kind": kind, "effective": "", "year": year,
            "member": member, "area_km2": 0.0, "basis": "order", "source": "O.C. 1/2010",
            "geom": geom, **kw}


BASE = {"city": box(0, 0, 2, 1), "county": box(2, 0, 5, 1), "town": box(5, 0, 6, 1)}
ANNEX = piece(geom=box(1, 0, 2, 1))                                     # in the city
WITHDRAW = piece("p2", "withdraw", 2012, "county", box(3, 0, 4, 1))     # in the county


@pytest.mark.parametrize("d, year", [
    ("2019-01-01", 2019), ("2018-06-18", 2018), ("2007-07-01", 2007), ("2007-07-02", 2008)])
def test_year_in_force_is_the_first_july_1_on_or_after(d, year):
    assert bb.year_in_force(date.fromisoformat(d)) == year


def test_members_in_year_gives_pieces_back_before_they_take_effect():
    y2009 = bb.members_in_year(BASE, "city", [ANNEX, WITHDRAW], 2009)
    assert y2009["city"].equals(box(0, 0, 1, 1).union(box(3, 0, 4, 1)))
    assert y2009["county"].equals(box(1, 0, 3, 1).union(box(4, 0, 5, 1)))
    y2012 = bb.members_in_year(BASE, "city", [ANNEX, WITHDRAW], 2012)
    assert all(y2012[m].equals(BASE[m]) for m in BASE)


def test_coverage_check_passes_a_clean_year():
    cov = bb.members_in_year(BASE, "city", [ANNEX, WITHDRAW], 2009)
    bb.check_coverage(cov, shapely.union_all(list(BASE.values())), tol_m2=1e-9)
    bb.check_returned_area(cov, BASE, "city", [ANNEX, WITHDRAW], 2009, tol_m2=1e-9)


@pytest.mark.parametrize("mutate, msg", [
    (lambda c: {**c, "town": box(4.5, 0, 6, 1)}, "overlap"),
    (lambda c: {**c, "town": box(5.5, 0, 6, 1)}, "union differs"),
    (lambda c: {**c, "town": shapely.GeometryCollection([box(5, 0, 6, 1)])}, "GeometryCollection"),
    (lambda c: {**c, "town": shapely.Polygon()}, "empty=True"),
])
def test_coverage_check_fails_overlaps_gaps_and_non_polygons(mutate, msg):
    with pytest.raises(bb.BuildError, match=msg):
        bb.check_coverage(mutate(dict(BASE)), shapely.union_all(list(BASE.values())), tol_m2=1e-9)


def test_returned_area_check_fails_a_piece_given_to_the_wrong_member():
    wrong = bb.members_in_year(BASE, "city", [{**ANNEX, "member": "town"}], 2009)
    with pytest.raises(bb.BuildError, match="county"):
        bb.check_returned_area(wrong, BASE, "city", [ANNEX], 2009, tol_m2=1e-9)


def test_faces_dissolve_to_the_same_members_as_the_overlay():
    pieces = [ANNEX, WITHDRAW]
    faces = {**{m: g for m, g in BASE.items()}}
    faces["city"] = box(0, 0, 1, 1)
    faces["county"] = box(2, 0, 3, 1).union(box(4, 0, 5, 1))
    faces.update({("piece", p["layer_key"]): p["geom"] for p in pieces})
    for y in (2009, 2011, 2012):
        own = bb.owners(list(BASE), "city", pieces, y)
        expect = bb.members_in_year(BASE, "city", pieces, y)
        for m in BASE:
            assert bb.coverage_union_all(faces, own, m).equals(expect[m]), (y, m)


def test_periods_merge_years_with_equal_geometry():
    by_year = {2000: {"a": box(0, 0, 1, 1)}, 2001: {"a": box(0, 0, 1, 1)},
               2002: {"a": box(0, 0, 2, 1)}, 2003: {"a": box(0, 0, 1, 1)}}
    assert [(m, a, b) for m, a, b, _ in bb.periods(by_year)] == [
        ("a", 2000, 2001), ("a", 2002, 2002), ("a", 2003, 2003)]


def test_d3_winding_check_tells_the_two_orders_apart():
    holed = box(0, 0, 4, 4).difference(box(1, 1, 2, 2))
    rfc = shapely.geometry.mapping(shapely.orient_polygons(holed, exterior_cw=False))
    assert not bb.is_d3_wound(rfc)
    assert bb.is_d3_wound(shapely.geometry.mapping(bb.d3_wound(holed)))


RING = {"r": {"county", "town"}}
CORES = {"r": "city"}


def test_pieces_table_check_passes_a_good_table():
    ann = [{"effective": "2010-01-01", "gainer": "city", "loser": "county"}]
    bb.check_pieces_table([piece(effective="2010-01-01")], RING, ann, CORES)


@pytest.mark.parametrize("row, ann, msg", [
    (piece(member="city"), [], "not a ring member"),
    (piece(source=" "), [], "empty source"),
    (piece(basis="guess"), [], "basis"),
    (piece(effective="2010-07-02"), [], "year 2010 but effective"),
    (piece(), [{"effective": "2010-01-01", "gainer": "city", "loser": "town"}], "no piece"),
    (piece(), [{"effective": "2011-01-01", "gainer": "city", "loser": "county"}], "no piece"),
])
def test_pieces_table_check_fails_each_defect(row, ann, msg):
    with pytest.raises(bb.BuildError, match=msg):
        bb.check_pieces_table([row], RING, ann, CORES)


def test_layer_match_fails_an_unlisted_piece_and_a_stale_row():
    rows = [piece("a", year=2005)]
    bb.match_layer(rows, {("r", "a"): ("annex", 2005), ("r", "old"): ("annex", 1990)}, 1997)
    with pytest.raises(bb.BuildError, match="in the layer, not the table"):
        bb.match_layer(rows, {("r", "a"): ("annex", 2005), ("r", "b"): ("annex", 2023)}, 1997)
    with pytest.raises(bb.BuildError, match="table"):
        bb.match_layer(rows, {("r", "a"): ("annex", 2006)}, 1997)
    with pytest.raises(bb.BuildError, match="table"):
        bb.match_layer(rows + [piece("gone")], {("r", "a"): ("annex", 2005)}, 1997)


def _edmonton_raw(tmp_path, annex_date):
    row = {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [
               [[-113.5, 53.6], [-113.49, 53.6], [-113.49, 53.61], [-113.5, 53.6]]]},
           "properties": {"annex_id": "32", "annex_date": f"{annex_date}T00:00:00.000",
                          "annex_description": "Annexation from Sturgeon County"}}
    (tmp_path / "edmonton_annexations.geojson").write_text(json.dumps({"features": [row]}))
    return tmp_path


def test_the_layers_sturgeon_date_is_replaced_by_the_orders(tmp_path):
    row, = bb.edmonton_layer(_edmonton_raw(tmp_path, "2018-06-18"))
    assert (row["date"], row["year"]) == (date(2019, 1, 1), 2019)


def test_a_layer_date_the_fix_does_not_expect_fails(tmp_path):
    with pytest.raises(bb.BuildError, match="LAYER_DATE_FIX"):
        bb.edmonton_layer(_edmonton_raw(tmp_path, "2019-01-01"))


# --- the real tree -------------------------------------------------------------

def _csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


REGIONS = _csv(DATA / "regions.csv")
PIECES = bb.load_pieces(DATA / "boundary_pieces.csv")


def test_committed_pieces_table_passes_its_checks():
    ring = {}
    for r in REGIONS:
        if r["role"] == "ring":
            ring.setdefault(r["region"], set()).add(r["muni_id"])
    cores = {r["region"]: r["muni_id"] for r in REGIONS if r["role"] == "core"}
    bb.check_pieces_table(PIECES, ring, _csv(DATA / "annexations.csv"), cores)


def test_only_the_two_2023_calgary_pieces_rest_on_adjacency():
    # The SPEC wants each loser from its Order. A new adjacency row is a decision
    # (docs/ASSUMPTIONS.md A22), not a quiet addition.
    assert sorted(r["layer_key"] for r in PIECES if r["basis"] == "adjacency") == [
        "Order in Council 364/2021", "Withdrawn 2023, Order in Council 210/2023"]


def _features(region):
    path = OUT / f"boundaries_{region}.geojson"
    if not path.is_file():
        pytest.skip(f"{path.name} not built")
    return json.loads(path.read_text())["features"]


def test_the_sturgeon_piece_takes_effect_in_2019():
    # O.C. 360/2018 and StatCan 92F0009X both say 2019-01-01; the city layer says 2018-06-18.
    row, = [r for r in PIECES if r["member"] == "sturgeon"]
    assert (row["effective"], row["year"]) == ("2019-01-01", 2019)
    starts = {f["properties"]["valid_from"] for f in _features("edmonton")
              if f["properties"]["member_id"] in ("edmonton", "sturgeon")
              and f["properties"]["basis"] == "year_line"}
    assert starts == {1997, 2019}


def _year(features, y):
    return {f["properties"]["member_id"]: bb.to_3400(shape(f["geometry"])) for f in features
            if f["properties"]["basis"] == "year_line"
            and f["properties"]["valid_from"] <= y <= f["properties"]["valid_to"]}


# Measured on the committed output 2026-12-08: union drift ≤ 1,688 m² (slivers
# under MIN_PART_M2 dropped after rounding), overlap ≤ 11 m², each year's step
# within 3,227 m² of the pieces table. The smallest piece is 25,000 m².
OUTPUT_TOL_M2 = 5000.0
REGION_CORES = [(r["region"], r["muni_id"]) for r in REGIONS if r["role"] == "core"]


@pytest.mark.parametrize("region, core", REGION_CORES)
def test_every_member_has_one_polygon_in_every_year(region, core):
    feats = _features(region)
    members = {r["muni_id"] for r in REGIONS if r["region"] == region}
    for y in YEARS:
        hits = [f["properties"]["member_id"] for f in feats
                if f["properties"]["basis"] == "year_line"
                and f["properties"]["valid_from"] <= y <= f["properties"]["valid_to"]]
        assert sorted(hits) == sorted(members), y
    for f in feats:
        p = f["properties"]
        assert p["side"] == ("core" if p["member_id"] == core else "ring")
        assert f["geometry"]["type"] in ("Polygon", "MultiPolygon")


@pytest.mark.parametrize("region, core", REGION_CORES)
def test_each_year_covers_2025s_land_without_overlap(region, core):
    feats = _features(region)
    union_2025 = shapely.union_all(list(_year(feats, bb.LAST_YEAR).values()))
    for y in YEARS:
        cov = _year(feats, y)
        ms = sorted(cov)
        overlap = sum(cov[a].intersection(cov[b]).area for i, a in enumerate(ms) for b in ms[i + 1:])
        drift = shapely.union_all(list(cov.values())).symmetric_difference(union_2025).area
        assert overlap < OUTPUT_TOL_M2 and drift < OUTPUT_TOL_M2, (y, overlap, drift)


@pytest.mark.parametrize("region, core", REGION_CORES)
def test_each_years_step_is_the_pieces_that_take_effect(region, core):
    feats = _features(region)
    rows = [r for r in PIECES if r["region"] == region]
    prev = _year(feats, bb.FIRST_YEAR)
    for y in YEARS[1:]:
        cur = _year(feats, y)
        expect = {m: 0.0 for m in cur}
        for r in rows:
            if r["year"] == y:
                a = r["area_km2"] * 1e6 * (1 if r["kind"] == "annex" else -1)
                expect[core] += a
                expect[r["member"]] -= a
        for m in cur:
            step = cur[m].area - prev[m].area
            assert abs(step - expect[m]) < OUTPUT_TOL_M2, (y, m, step, expect[m])
        prev = cur


def test_every_ring_is_wound_for_d3():
    for region, _ in REGION_CORES:
        bad = [f["properties"] for f in _features(region) if not bb.is_d3_wound(f["geometry"])]
        assert not bad, bad


def test_edmonton_snapshots_and_the_1982_area():
    snaps = {f["properties"]["valid_from"]: f for f in _features("edmonton")
             if f["properties"]["basis"] == "snapshot"}
    assert sorted(snaps) == [1980, 1982]
    assert all(f["properties"]["member_id"] == "edmonton" for f in snaps.values())
    # T-2's notes give 700.6 km² for the city after the 1982 annexation.
    area_1982 = bb.to_3400(shape(snaps[1982]["geometry"])).area / 1e6
    assert abs(area_1982 - 700.6) < 7.0, area_1982
    area_1980 = bb.to_3400(shape(snaps[1980]["geometry"])).area / 1e6
    assert area_1980 < area_1982 / 2, area_1980
