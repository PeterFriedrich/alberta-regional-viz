"""Fetch StatCan's July 1 population estimates by CSD (table 17-10-0155, 2021
boundaries) and write one row per member per year, with 1997–2000 appended from
src/backcast_population.py (T-13).

Decision 2026-10-02 (docs/SPEC_phase1.md §"Population basis"). Members are
joined through data/csd_crosswalk.csv (2021 rows); a member missing in any
year fails the run. The estimate status per year is parsed from the table's own
footnote, so a release that changes it fails until this parser is updated.

`population_asof` moves each value onto that year's boundaries, because FIR
dollars are reported on them (audit Q1,
docs/FINDINGS_per_capita_boundaries_2026-10-03.md). The table back-casts every
annexation to 2021 boundaries; data/annexations.csv (StatCan 92F0009X: date and
people moved) undoes that. An annexation counts from the first year whose
July 1, the estimate's reference date, falls on or after its effective date.

Usage:
    python src/fetch_population.py [--raw data/raw/population] [--out data/processed/population.csv]
                                   [--annexations data/annexations.csv]
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import urllib.request
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsonlog import event, get_logger  # noqa: E402
import backcast_population as bp  # noqa: E402

log = get_logger("fetch_population")

REPO = Path(__file__).resolve().parent.parent
PID = "17100155"
CSV_URL = f"https://www150.statcan.gc.ca/n1/tbl/csv/{PID}-eng.zip"
META_URL = "https://www150.statcan.gc.ca/t1/wds/rest/getCubeMetadata"
FIRST_YEAR = 2001
BOUNDARY_DATE = date(2021, 1, 1)  # 2021 Census boundaries are those in effect on this date
# 2021 CSD DGUIDs are "2021A0005" + the 7-digit SGC code.
CSD_DGUID = re.compile(r"^2021A0005(\d{7})$")
STATUS_NOTE = re.compile(
    r"final intercensal up to (\d{4}), final postcensal for (\d{4}), "
    r"updated postcensal for (\d{4}) to (\d{4}), and preliminary postcensal for (\d{4})")


class FetchError(Exception):
    pass


def _get(url: str, data: bytes | None = None) -> bytes:
    req = urllib.request.Request(url, data=data, headers={
        "User-Agent": "alberta-regional-viz", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read()


def year_status(footnotes: list[str]) -> dict[int, str]:
    """{year: status} from the footnote that states it; fails if none does."""
    for f in footnotes:
        m = STATUS_NOTE.search(f)
        if m:
            final, post, upd_a, upd_b, prelim = map(int, m.groups())
            out = {y: "final intercensal" for y in range(FIRST_YEAR, final + 1)}
            out[post] = "final postcensal"
            out.update({y: "updated postcensal" for y in range(upd_a, upd_b + 1)})
            out[prelim] = "preliminary postcensal"
            return out
    raise FetchError("no footnote states the estimate status by year — read the release notes")


def members(xwalk: Path, regions: Path) -> dict[str, dict]:
    """{csd_uid: region row} for the 2021 member rows of the crosswalk."""
    reg = {r["muni_id"]: r for r in csv.DictReader(regions.open())}
    out = {}
    for r in csv.DictReader(xwalk.open()):
        if r["census_year"] == "2021" and r["relation"] == "member":
            out[r["csd_uid"]] = reg[r["muni_id"]]
    if len(out) != len(reg):
        raise FetchError(f"crosswalk has {len(out)} 2021 member rows, regions.csv {len(reg)}")
    return out


def extract(table_rows, by_uid: dict[str, dict], status: dict[int, str], release: str) -> list[dict]:
    out = []
    for r in table_rows:
        m = CSD_DGUID.match(r["DGUID"] or "")
        if not m or m.group(1) not in by_uid:
            continue
        reg, year = by_uid[m.group(1)], int(r["REF_DATE"])
        if not r["VALUE"]:
            raise FetchError(f"{reg['muni_id']} {year}: empty value (status {r['STATUS']!r})")
        out.append({"muni_id": reg["muni_id"], "region": reg["region"], "role": reg["role"],
                    "year": year, "population": int(r["VALUE"]),
                    "estimate_status": status.get(year, ""), "csd_uid": m.group(1),
                    "release": release})
    years = sorted({r["year"] for r in out})
    if not years or years[0] != FIRST_YEAR:
        raise FetchError(f"expected the series to start in {FIRST_YEAR}, got {years[:1]}")
    have = {(r["muni_id"], r["year"]) for r in out}
    missing = [(reg["muni_id"], y) for reg in by_uid.values() for y in years
               if (reg["muni_id"], y) not in have]
    if missing or len(have) != len(out):
        raise FetchError(f"missing member-years {missing[:10]} or duplicate rows")
    unstated = sorted({r["year"] for r in out if not r["estimate_status"]})
    if unstated:
        raise FetchError(f"no estimate status for years {unstated}")
    return sorted(out, key=lambda r: (r["region"], r["role"] != "core", r["muni_id"], r["year"]))


def add_asof(rows: list[dict], events: list[dict]) -> list[dict]:
    """Add `population_asof` to each row. Names in an event that aren't members are
    neighbours outside the region; an event with no member fails."""
    asof = {(r["muni_id"], r["year"]): r["population"] for r in rows}
    munis = {r["muni_id"] for r in rows}
    years = sorted({r["year"] for r in rows})
    for e in events:
        if not {e["gainer"], e["loser"]} & munis:
            raise FetchError(f"annexation {e} involves no member")
        d, n = date.fromisoformat(e["effective"]), int(e["people"])
        for y in years:
            in_effect = d <= date(y, 7, 1)
            # The table counts annexed people where they live on 2021 boundaries.
            if d <= BOUNDARY_DATE and not in_effect:
                sign = -1
            elif d > BOUNDARY_DATE and in_effect:
                sign = 1
            else:
                continue
            if e["gainer"] in munis:
                asof[(e["gainer"], y)] += sign * n
            if e["loser"] in munis:
                asof[(e["loser"], y)] -= sign * n
    out = []
    for r in rows:
        r = dict(r)
        items = list(r.items())
        i = [k for k, _ in items].index("population") + 1
        out.append(dict(items[:i] + [("population_asof", asof[(r["muni_id"], r["year"])])] + items[i:]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", type=Path, default=REPO / "data/raw/population")
    ap.add_argument("--out", type=Path, default=REPO / "data/processed/population.csv")
    ap.add_argument("--crosswalk", type=Path, default=REPO / "data/csd_crosswalk.csv")
    ap.add_argument("--regions", type=Path, default=REPO / "data/regions.csv")
    ap.add_argument("--annexations", type=Path, default=REPO / "data/annexations.csv")
    ap.add_argument("--census", type=Path, default=REPO / "data/census_2001_csd.csv")
    ap.add_argument("--cd", type=Path, default=REPO / "data/cd_estimates.csv")
    args = ap.parse_args(argv)
    args.raw.mkdir(parents=True, exist_ok=True)

    meta = json.loads(_get(META_URL, json.dumps([{"productId": int(PID)}]).encode()))[0]["object"]
    release = meta["releaseTime"][:10]
    status = year_status([f["footnotesEn"] for f in meta.get("footnote", [])])

    body = _get(CSV_URL)
    (args.raw / f"{PID}-eng.zip").write_bytes(body)
    (args.raw / "manifest.json").write_text(json.dumps({
        "table": PID, "url": CSV_URL, "title": meta["cubeTitleEn"], "release": release,
        "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1) + "\n")

    with zipfile.ZipFile(io.BytesIO(body)) as z, z.open(f"{PID}.csv") as f:
        rows = extract(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")),
                       members(args.crosswalk, args.regions), status, release)
    rows = add_asof(rows, list(csv.DictReader(args.annexations.open())))
    # 1997–2000 come from the back-cast (T-13); writing without them would drop them.
    rows = bp.merge(rows, bp.backcast(rows, list(csv.DictReader(args.census.open())),
                                      list(csv.DictReader(args.cd.open()))))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    event(log, "wrote population", path=str(args.out), rows=len(rows), release=release,
          years=[rows[0]["year"], max(r["year"] for r in rows)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
