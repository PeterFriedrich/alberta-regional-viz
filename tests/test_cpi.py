"""CPI deflator (decision 2026-12-04, TODO T-12): StatCan 18-10-0005-01 Alberta
all-items, one row per year, `to_2025_dollars` = CPI 2025 / CPI year. The
real-data tests read the committed data/processed/cpi_alberta.csv (from
src/fetch_cpi.py)."""
import csv
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import fetch_cpi as fc  # noqa: E402

PROCESSED = REPO / "data/processed"
CPI = {int(r["year"]): r for r in csv.DictReader((PROCESSED / "cpi_alberta.csv").open())}


def _years(name, col="year", shift=0):
    return {int(r[col]) + shift for r in csv.DictReader((PROCESSED / name).open())}


def test_cpi_covers_every_dollar_output_year():
    # The assessment companion view deflates taxation year T by T-1's CPI: the
    # assessment is valued at July 1 of the year before (docs/ASSUMPTIONS.md A16).
    need = (_years("transfers_per_capita.csv") | _years("spending_per_capita.csv")
            | _years("core_ring_share.csv", "taxation_year", -1))
    assert need - set(CPI) == set()
    assert set(CPI) == set(range(min(CPI), max(CPI) + 1))


def test_base_year_is_one_and_every_factor_is_the_index_ratio():
    col = f"to_{fc.BASE_YEAR}_dollars"
    assert float(CPI[fc.BASE_YEAR][col]) == 1.0
    base = float(CPI[fc.BASE_YEAR]["cpi_2002_100"])
    for y, r in CPI.items():
        assert float(r[col]) == pytest.approx(base / float(r["cpi_2002_100"]), abs=1e-6), y


def _row(year, value="100.0", **over):
    r = {"VECTOR": fc.VECTOR, "REF_DATE": str(year), "VALUE": value, "STATUS": "", **fc.SERIES}
    r.update(over)
    return r


def test_extract_fails_on_a_missing_year():
    rows = [_row(y) for y in range(fc.FIRST_YEAR, fc.BASE_YEAR + 1) if y != 2010]
    with pytest.raises(fc.FetchError, match="2010"):
        fc.extract(rows, "r")
    assert len(fc.extract(rows + [_row(2010)], "r")) == fc.BASE_YEAR - fc.FIRST_YEAR + 1


def test_extract_fails_when_the_vector_is_another_series():
    rows = [_row(y) for y in range(fc.FIRST_YEAR, fc.BASE_YEAR + 1)]
    rows[3] = _row(rows[3]["REF_DATE"], GEO="Canada")
    with pytest.raises(fc.FetchError, match="Canada"):
        fc.extract(rows, "r")


def test_extract_keeps_only_first_to_base_year():
    # A blank cell outside the range must not fail a refresh, and a next year's
    # CPI must not join the table until BASE_YEAR is moved on purpose.
    rows = ([_row(fc.FIRST_YEAR - 1, value="")] + [_row(y) for y in range(fc.FIRST_YEAR, fc.BASE_YEAR + 1)]
            + [_row(fc.BASE_YEAR + 1, value="101.0")])
    assert [r["year"] for r in fc.extract(rows, "r")] == list(range(fc.FIRST_YEAR, fc.BASE_YEAR + 1))
