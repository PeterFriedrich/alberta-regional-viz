"""backcast_population: 1997–2000 member population, method C (T-13). Reads the
committed population.csv and the two committed source extracts."""
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import backcast_population as bp  # noqa: E402
import fetch_population as fp  # noqa: E402

POP = list(csv.DictReader((REPO / "data/processed/population.csv").open()))
CENSUS = list(csv.DictReader((REPO / "data/census_2001_csd.csv").open()))
CD = list(csv.DictReader((REPO / "data/cd_estimates.csv").open()))
MODELLED = [r for r in POP if int(r["year"]) in bp.YEARS]


def test_committed_rows_are_the_modules_output():
    got = bp.backcast(POP, CENSUS, CD)
    want = {(r["muni_id"], int(r["year"])): r for r in MODELLED}
    assert len(got) == len(want) == 21 * 4
    for r in got:
        w = want[(r["muni_id"], r["year"])]
        assert (str(r["population"]), str(r["population_asof"]), r["estimate_status"]) == (
            w["population"], w["population_asof"], w["estimate_status"]), r


def test_pinned_values():
    v = {(r["muni_id"], int(r["year"])): int(r["population_asof"]) for r in MODELLED}
    assert v[("edmonton", 1997)] == 642542 and v[("calgary", 2000)] == 883693
    assert v[("okotoks", 1997)] == 9362


def test_the_model_meets_the_2001_estimate_on_every_side():
    """The model run at 2001 against 17-10-0155 on 2001 boundaries: the seam a
    reader sees between modelled 2000 and estimated 2001."""
    asof = {r["muni_id"]: int(r["population_asof"]) for r in POP if r["year"] == "2001"}
    side = defaultdict(lambda: [0, 0])
    for r in bp.backcast(POP, CENSUS, CD, years=[2001]):
        k = (r["region"], r["role"])
        side[k][0] += r["population"]
        side[k][1] += asof[r["muni_id"]]
        if r["estimate_status"] == bp.STATUS:
            assert abs(r["population"] / asof[r["muni_id"]] - 1) < 0.01, r
    assert len(side) == 4
    for k, (m, e) in side.items():
        assert abs(m / e - 1) < 0.005, (k, m, e)


def test_boundary_and_map_correction_flags():
    status = {r["muni_id"]: r["estimate_status"] for r in MODELLED}
    on_2001 = {m for m, s in status.items() if bp.ON_2001_BOUNDARIES in s}
    assert on_2001 == {"beaumont", "leduc_city", "leduc_county", "parkland", "foothills", "okotoks"}
    assert {m for m, s in status.items() if bp.MAP_CORRECTION in s} == {"chestermere", "rocky_view"}
    assert all(s.startswith(bp.STATUS) for s in status.values())
    assert all(r["population"] == r["population_asof"] for r in MODELLED)


def test_build_notes_name_the_flagged_members():
    rows = list(csv.DictReader((REPO / "data/processed/transfers_per_capita.csv").open()))
    note = {(r["region"], r["unit"], int(r["year"])): r["basis_note"] for r in rows}
    assert "this year's population is modelled" in note[("edmonton", "ring", 1999)]
    assert "beaumont, leduc_city, leduc_county, parkland" in note[("edmonton", "ring", 1999)]
    assert "modelled" not in note[("edmonton", "ring", 2001)]
    assert "boundaries" not in note[("edmonton", "core", 1999)].split("population is modelled")[1]


def test_a_refetch_keeps_the_modelled_rows(tmp_path, monkeypatch):
    """fetch_population rewrites population.csv; the 1997–2000 rows must survive it."""
    uid = {r["muni_id"]: r["csd_uid"] for r in POP}
    lines = ["REF_DATE,DGUID,VALUE,STATUS"] + [
        f"{r['year']},2021A0005{uid[r['muni_id']]},{r['population']}," for r in POP
        if int(r["year"]) >= 2001]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(f"{fp.PID}.csv", "\n".join(lines) + "\n")
    meta = [{"object": {"releaseTime": "2026-01-14T08:30", "cubeTitleEn": "t", "footnote": [{"footnotesEn":
            "final intercensal up to 2020, final postcensal for 2021, updated postcensal for 2022 to 2024, "
            "and preliminary postcensal for 2025"}]}}]
    monkeypatch.setattr(fp, "_get", lambda url, data=None: json.dumps(meta).encode() if data else buf.getvalue())
    out = tmp_path / "population.csv"
    assert fp.main(["--raw", str(tmp_path / "raw"), "--out", str(out)]) == 0
    got = list(csv.DictReader(out.open()))
    assert [r for r in got if int(r["year"]) in bp.YEARS] == MODELLED
