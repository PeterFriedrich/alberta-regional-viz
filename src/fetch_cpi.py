"""Fetch StatCan's annual CPI (table 18-10-0005-01) and write Alberta all-items
as a deflator table, one row per year.

Decision 2026-12-04 (TODO T-12, docs/SPEC_phase1.md §"Dollars"): outputs stay
in nominal dollars, and a chart converts them with `to_2025_dollars`, the
2025 index over the year's. One table serves transfers, spending and the
assessment companion view. A year missing from FIRST_YEAR to BASE_YEAR fails
the run, as does a series whose geography, product or unit is not the one
named here.

Usage:
    python src/fetch_cpi.py [--raw data/raw/cpi] [--out data/processed/cpi_alberta.csv]
"""
import argparse
import csv
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsonlog import event, get_logger  # noqa: E402

log = get_logger("fetch_cpi")

REPO = Path(__file__).resolve().parent.parent
PID = "18100005"
CSV_URL = f"https://www150.statcan.gc.ca/n1/tbl/csv/{PID}-eng.zip"
META_URL = "https://www150.statcan.gc.ca/t1/wds/rest/getCubeMetadata"
VECTOR = "v41694625"  # Alberta, All-items, 2002=100
SERIES = {"GEO": "Alberta", "Products and product groups": "All-items", "UOM": "2002=100"}
FIRST_YEAR = 1994  # raw FIR Schedule D transfers start here; the outputs start later (2001, 1996)
BASE_YEAR = 2025   # the last year of every dollar output; the table stops here too
BASIS = (f"StatCan 18-10-0005-01 annual average CPI, Alberta all-items (2002=100, {VECTOR}); "
         f"to_{BASE_YEAR}_dollars = CPI {BASE_YEAR} / CPI year")


class FetchError(Exception):
    pass


def _get(url: str, data: bytes | None = None) -> bytes:
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "alberta-regional-viz", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read()


def extract(table_rows, release: str) -> list[dict]:
    cpi = {}
    for r in table_rows:
        if r["VECTOR"] != VECTOR:
            continue
        wrong = {k: r[k] for k, v in SERIES.items() if r[k] != v}
        if wrong:
            raise FetchError(f"{VECTOR} is no longer {SERIES}: {wrong}")
        year = int(r["REF_DATE"])
        if not FIRST_YEAR <= year <= BASE_YEAR:
            continue  # a later year's CPI waits for a deliberate move of BASE_YEAR
        if not r["VALUE"]:
            raise FetchError(f"{year}: empty value (status {r['STATUS']!r})")
        if year in cpi:
            raise FetchError(f"{year}: duplicate row")
        cpi[year] = float(r["VALUE"])
    missing = [y for y in range(FIRST_YEAR, BASE_YEAR + 1) if y not in cpi]
    if missing:
        raise FetchError(f"no CPI for years {missing}")
    base = cpi[BASE_YEAR]
    return [{"year": y, "cpi_2002_100": cpi[y],
             f"to_{BASE_YEAR}_dollars": round(base / cpi[y], 6),
             "release": release, "basis_note": BASIS}
            for y in sorted(cpi)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", type=Path, default=REPO / "data/raw/cpi")
    ap.add_argument("--out", type=Path, default=REPO / "data/processed/cpi_alberta.csv")
    args = ap.parse_args(argv)
    args.raw.mkdir(parents=True, exist_ok=True)

    meta = json.loads(_get(META_URL, json.dumps([{"productId": int(PID)}]).encode()))[0]["object"]
    release = meta["releaseTime"][:10]

    body = _get(CSV_URL)
    (args.raw / f"{PID}-eng.zip").write_bytes(body)
    (args.raw / "manifest.json").write_text(json.dumps({
        "table": PID, "url": CSV_URL, "title": meta["cubeTitleEn"], "release": release,
        "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1) + "\n")

    with zipfile.ZipFile(io.BytesIO(body)) as z, z.open(f"{PID}.csv") as f:
        rows = extract(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")), release)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    event(log, "wrote cpi", path=str(args.out), rows=len(rows), release=release,
          years=[rows[0]["year"], rows[-1]["year"]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
