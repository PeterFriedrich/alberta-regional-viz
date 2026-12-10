"""data/events.csv: the guards in docs/SPEC_phase1.md §"Phase 3" (Guards).

Fixture tests prove each check fires; the last test runs them on the committed table.
"""
import csv
import re
from datetime import date
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parent.parent / "data"
HEADER = ["date", "precision", "region", "kind", "title", "source"]
REGIONS = {"edmonton", "calgary", "both"}
KINDS = {"filing", "order", "annexation", "withdrawal", "planning", "funding"}
DATE_FORM = {"day": r"\d{4}-\d{2}-\d{2}", "month": r"\d{4}-\d{2}", "year": r"\d{4}"}
PIECE_KIND = {"annex": "annexation", "withdraw": "withdrawal"}


def check_events(rows: list[dict], pieces: list[dict]) -> list[str]:
    """Every problem in the events table, as text; [] when it passes."""
    bad = []
    for i, r in enumerate(rows, start=2):
        where = f"line {i} ({r.get('date')!r})"
        if not r["source"].strip():
            bad.append(f"{where}: no source")
        form = DATE_FORM.get(r["precision"])
        if form is None:
            bad.append(f"{where}: precision {r['precision']!r}")
        elif not re.fullmatch(form, r["date"]):
            bad.append(f"{where}: date is not at {r['precision']} precision")
        else:
            try:
                date.fromisoformat((r["date"] + "-01-01")[:10])
            except ValueError:
                bad.append(f"{where}: not a date")
        if r["region"] not in REGIONS:
            bad.append(f"{where}: region {r['region']!r}")
        if r["kind"] not in KINDS:
            bad.append(f"{where}: kind {r['kind']!r}")
        if not r["title"].strip():
            bad.append(f"{where}: no title")
        # LAB Order 9241 was disapproved by O.C. 700/81: never an event, and not named.
        if "9241" in r["title"] + r["source"]:
            bad.append(f"{where}: names LAB Order 9241")
    # Each core piece the map draws after 1997 has its event, at its date or its year.
    for p in pieces:
        want = p["effective"] or p["year"]
        if not any(r["region"] == p["region"] and r["kind"] == PIECE_KIND[p["kind"]]
                   and (r["date"] == want if p["effective"] else r["date"][:4] == want)
                   for r in rows):
            bad.append(f"piece {p['region']} {p['layer_key']!r} ({want}): no {PIECE_KIND[p['kind']]} event")
    return bad


def load(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


# --- fixtures ------------------------------------------------------------------

def event(**kw):
    return {"date": "2019-01-01", "precision": "day", "region": "edmonton",
            "kind": "annexation", "title": "Edmonton annexes land", "source": "O.C. 1/2018", **kw}


def piece(**kw):
    return {"region": "edmonton", "layer_key": "33", "kind": "annex",
            "effective": "2019-01-01", "year": "2019", **kw}


def test_a_clean_table_passes():
    rows = [event(), event(date="1979-03", precision="month", kind="filing"),
            event(date="1995", precision="year", region="both", kind="planning"),
            event(date="2023", precision="year", region="calgary", kind="withdrawal")]
    pieces = [piece(), piece(region="calgary", kind="withdraw", effective="", year="2023")]
    assert check_events(rows, pieces) == []


@pytest.mark.parametrize("row, msg", [
    (event(source=" "), "no source"),
    (event(precision="season"), "precision 'season'"),
    (event(date="1979-03", precision="day"), "not at day precision"),
    (event(date="1979-03-20", precision="month"), "not at month precision"),
    (event(date="1995-09", precision="year"), "not at year precision"),
    (event(date="1979-13", precision="month"), "not a date"),
    (event(region="alberta"), "region 'alberta'"),
    (event(kind="cause"), "kind 'cause'"),
    (event(title=""), "no title"),
    (event(date="1978-01-01", title="LAB Order 9241 takes effect"), "Order 9241"),
    (event(source="Municipal Affairs index: City of Edmonton Order 9241"), "Order 9241"),
])
def test_each_row_check_fires(row, msg):
    bad = check_events([row], [])
    assert len(bad) == 1 and msg in bad[0], bad


@pytest.mark.parametrize("pc, rows", [
    (piece(), [event(date="2019-01-02")]),                       # dated piece, wrong day
    (piece(), [event(kind="withdrawal")]),                        # wrong kind
    (piece(), [event(region="calgary")]),                         # wrong region
    (piece(effective="", year="2023"), [event(date="2022", precision="year")]),
])
def test_a_piece_without_its_event_fails(pc, rows):
    bad = check_events(rows, [pc])
    assert len(bad) == 1 and "no annexation event" in bad[0], bad


# --- the committed table -------------------------------------------------------

def test_committed_events_table_passes_its_checks():
    header, rows = load(DATA / "events.csv")
    assert header == HEADER
    _, pieces = load(DATA / "boundary_pieces.csv")
    assert check_events(rows, pieces) == []
    assert rows == sorted(rows, key=lambda r: r["date"]), "rows out of date order"
