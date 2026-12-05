"""Model member population for 1997–2000, the years before StatCan's CSD
estimates (17-10-0155) begin, and append them to population.csv.

T-13, method C (Peter, 2026-12-04; build choice 2026-12-05): a member's share of
its census division, geometric between the 1996 and 2001 census counts, times
the division's July 1 estimate (17-10-0039, spliced to 17-10-0152 at 2001).
Every member sits in one division (CD 11 Edmonton's, CD 6 Calgary's). A
back-test on 2006–16 put each side within ±0.76% of the estimates (research
folder `t13_population_1997_2000_2026-12-04`).

The 2001 census gives 1996 counts on 2001 boundaries only. Six members' counts
were adjusted (`boundary_adjusted`), so their 1997–2000 rows are on 2001
boundaries, not each year's own, and say so in `estimate_status`
(docs/ASSUMPTIONS.md A19: side totals are unaffected). The 2001 census also
leaves Chestermere's 442-person map correction inside Rocky View, which the
estimates from 2001 do not, so both members step at 2001 and are flagged too.

Usage:
    python src/backcast_population.py [--population data/processed/population.csv]
                                      [--census data/census_2001_csd.csv] [--cd data/cd_estimates.csv]
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsonlog import event, get_logger  # noqa: E402

log = get_logger("backcast_population")

REPO = Path(__file__).resolve().parent.parent
YEARS = range(1997, 2001)
STATUS = "modelled: CD share"
ON_2001_BOUNDARIES = "1996 count on 2001 boundaries (side totals: ASSUMPTIONS A19)"
MAP_CORRECTION = "2001 census map correction not applied (442 people, Rocky View to Chestermere)"
MAP_CORRECTED = {"chestermere", "rocky_view"}
RELEASE = "17-10-0039 (archived); 2001 Census"


class BackcastError(Exception):
    pass


def backcast(pop_rows: list[dict], census_rows: list[dict], cd_rows: list[dict], years=YEARS) -> list[dict]:
    """Modelled rows for `years` (1997–2000; 2001 for the seam check) for every member that
    has a 2001 row, same columns."""
    census = {r["unit"]: r for r in census_rows}
    cd_est = {(r["table"], int(r["year"]), r["cd"]): int(r["population"]) for r in cd_rows}
    first = {r["muni_id"]: r for r in pop_rows if int(r["year"]) == 2001}
    no_2001 = sorted({r["muni_id"] for r in pop_rows} - set(first))
    if no_2001 or not first:
        raise BackcastError(f"no 2001 population row to model from for {no_2001 or 'any member'}")
    missing = sorted(set(first) - set(census))
    if missing:
        raise BackcastError(f"no 2001 census row for {missing}")
    out = []
    for mid, r01 in first.items():
        c = census[mid]
        cd = c["cd"]
        try:
            div = census[f"cd{cd}"]
            splice = cd_est[("17-10-0152", 2001, cd)] / cd_est[("17-10-0039", 2001, cd)]
            est = {y: cd_est[("17-10-0039", y, cd)] for y in years}
        except KeyError as e:
            raise BackcastError(f"{mid}: no division input {e}") from None
        s96 = int(c["census_1996_on_2001_boundaries"]) / int(div["census_1996_on_2001_boundaries"])
        s01 = int(c["census_2001"]) / int(div["census_2001"])
        flags = [STATUS]
        if c["boundary_adjusted"] == "yes":
            flags.append(ON_2001_BOUNDARIES)
        if mid in MAP_CORRECTED:
            flags.append(MAP_CORRECTION)
        for y in years:
            p = round(s96 * (s01 / s96) ** ((y - 1996) / 5) * est[y] * splice)
            row = dict(r01)
            # Annexations after 2001 differ between the two columns by the same amount in
            # every year before them, so 2001's gap puts the model on 2021 boundaries.
            to_2021 = int(r01["population"]) - int(r01["population_asof"])
            row.update({"year": y, "population": p + to_2021, "population_asof": p,
                        "estimate_status": "; ".join(flags), "release": RELEASE})
            out.append(row)
    return out


def merge(pop_rows: list[dict], modelled: list[dict]) -> list[dict]:
    """Replace any earlier modelled rows with `modelled`, in population.csv's order."""
    kept = [r for r in pop_rows if int(r["year"]) not in YEARS]
    order = {m: i for i, m in enumerate(dict.fromkeys(r["muni_id"] for r in kept))}
    return sorted(kept + modelled, key=lambda r: (order[r["muni_id"]], int(r["year"])))


def note(status_by_member: dict) -> str:
    """The basis_note clause for a unit-year, from its members' estimate_status."""
    flagged = {m: s for m, s in status_by_member.items() if s.startswith(STATUS)}
    if not flagged:
        return ""
    by_flag = {}
    for m, s in sorted(flagged.items()):
        for f in s.split("; ")[1:]:
            by_flag.setdefault(f, []).append(m)
    return ("; this year's population is modelled, not 17-10-0155 (member share of its census division x the division's "
            "July 1 estimate, 17-10-0039)" + "".join(f"; {f}: {', '.join(ms)}" for f, ms in sorted(by_flag.items())))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--population", type=Path, default=REPO / "data/processed/population.csv")
    ap.add_argument("--census", type=Path, default=REPO / "data/census_2001_csd.csv")
    ap.add_argument("--cd", type=Path, default=REPO / "data/cd_estimates.csv")
    args = ap.parse_args(argv)
    with args.population.open(newline="") as f:
        rows = list(csv.DictReader(f))
    modelled = backcast(rows, list(csv.DictReader(args.census.open())), list(csv.DictReader(args.cd.open())))
    rows = merge(rows, modelled)
    with args.population.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    event(log, "wrote modelled population", path=str(args.population), rows=len(modelled),
          years=[min(YEARS), max(YEARS)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
