"""Build the map app's data files from committed files only.

docs/SPEC_phase1.md §"Phase 4 build" (decided 2026-12-22). Writes to `web/data/`:

- `boundaries_edmonton.json`, `boundaries_calgary.json`: the committed boundary files,
  byte for byte.
- `panels.json`: per region, its members, its `nr` share rows for 1997–2025, the
  figures the share caveat quotes, and the events its panel draws.

The build stops when a stop on the slider would have nothing or too much to draw, or
when the caveat's wording is no longer true of the data. Events left out are logged.

Usage:
    python src/build_web_data.py [--out web/data]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_boundaries import FIRST_YEAR, LAST_YEAR, SNAPSHOTS  # noqa: E402
from jsonlog import event, get_logger  # noqa: E402

log = get_logger("build_web_data")

REPO = Path(__file__).resolve().parent.parent
BASIS = "nr"
HEADLINE_START = 1999
CAVEAT_FROM, CAVEAT_TO = 2015, 2025
MEMBERSHIP = "2025 board membership applied to all years"
# v1 charts neither policing nor transfers, so it doesn't draw their events.
NOT_DRAWN_KINDS = {"funding"}


class BuildError(Exception):
    """An input the page could not show correctly."""


def nr_rows(share: list[dict], region: str) -> list[dict]:
    """The region's `nr` rows in year order, typed, each marked capped or not."""
    rows = sorted((r for r in share if r["region"] == region and r["basis"] == BASIS),
                  key=lambda r: int(r["taxation_year"]))
    years = [int(r["taxation_year"]) for r in rows]
    if years != list(range(FIRST_YEAR, LAST_YEAR + 1)):
        raise BuildError(f"{region}: years are not {FIRST_YEAR}-{LAST_YEAR}, once each: {years}")
    out = []
    for r in rows:
        year, core, ring = int(r["taxation_year"]), int(r["core_value"]), int(r["ring_value"])
        share_, capped = float(r["core_share"]), "capped" in r["basis_note"]
        if r["n_members_found"] != r["n_members_expected"]:
            raise BuildError(f"{region} {year}: {r['n_members_found']} of "
                             f"{r['n_members_expected']} members found")
        if abs(share_ - core / (core + ring)) > 1e-6:
            raise BuildError(f"{region} {year}: core_share {share_} is not core / (core + ring)")
        if capped != (year < HEADLINE_START):
            raise BuildError(f"{region} {year}: capped={capped} in basis_note")
        if MEMBERSHIP not in r["basis_note"]:
            raise BuildError(f"{region} {year}: basis_note doesn't state the membership basis")
        out.append({"taxation_year": year, "core_value": core, "ring_value": ring,
                    "core_share": share_, "capped": capped, "source": r["source"],
                    "basis_note": r["basis_note"]})
    return out


def caveat_figures(rows: list[dict]) -> dict:
    """The dollar changes the share caveat quotes, once its claims hold."""
    by_year = {r["taxation_year"]: r for r in rows}
    start, a, z = by_year[HEADLINE_START], by_year[CAVEAT_FROM], by_year[CAVEAT_TO]
    core = z["core_value"] / a["core_value"] - 1
    ring = z["ring_value"] / a["ring_value"] - 1
    if not core < 0 < ring:
        raise BuildError(f"caveat: core fell and ring rose {CAVEAT_FROM}-{CAVEAT_TO} is false: "
                         f"{core:+.3f}, {ring:+.3f}")
    after, total = a["core_share"] - z["core_share"], start["core_share"] - z["core_share"]
    if not after > total / 2:
        raise BuildError(f"caveat: most of the fall came after {CAVEAT_FROM} is false: "
                         f"{after:.3f} of {total:.3f}")
    return {"core_change": round(core, 6), "ring_change": round(ring, 6)}


def check_boundaries(features: list[dict], members: set[str], snapshots: tuple) -> None:
    """One polygon per member in every year, and exactly the expected snapshots."""
    props = [f["properties"] for f in features]
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        hits = sorted(p["member_id"] for p in props
                      if p["basis"] == "year_line" and p["valid_from"] <= year <= p["valid_to"])
        if hits != sorted(members):
            raise BuildError(f"{year}: polygons {hits}, members {sorted(members)}")
    found = tuple(sorted(p["valid_from"] for p in props if p["basis"] == "snapshot"))
    if found != tuple(snapshots):
        raise BuildError(f"snapshots {found}, expected {tuple(snapshots)}")


def split_events(rows: list[dict], regions) -> tuple[dict[str, list[dict]], list[dict]]:
    """({region: its panel's events}, the events no panel draws)."""
    panels, left_out = {r: [] for r in regions}, []
    for e in rows:
        if e["region"] not in (*regions, "both"):
            raise BuildError(f"event {e['date']}: region {e['region']!r} has no panel")
        if int(e["date"][:4]) > LAST_YEAR:
            raise BuildError(f"event {e['date']}: after the slider's last year, {LAST_YEAR}")
        if e["kind"] in NOT_DRAWN_KINDS:
            left_out.append(e)
            continue
        for region in regions:
            if e["region"] in (region, "both"):
                panels[region].append(e)
    return panels, left_out


def _read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--share", type=Path, default=REPO / "data/processed/core_ring_share.csv")
    ap.add_argument("--regions", type=Path, default=REPO / "data/regions.csv")
    ap.add_argument("--events", type=Path, default=REPO / "data/events.csv")
    ap.add_argument("--boundaries", type=Path, default=REPO / "data/processed")
    ap.add_argument("--out", type=Path, default=REPO / "web/data")
    args = ap.parse_args(argv)

    # Spelled out per region: tools/data_map.py reads the file names from this source.
    boundaries = {
        "edmonton": (args.boundaries / "boundaries_edmonton.geojson",
                     args.out / "boundaries_edmonton.json"),
        "calgary": (args.boundaries / "boundaries_calgary.geojson",
                    args.out / "boundaries_calgary.json"),
    }
    share, regions = _read(args.share), _read(args.regions)
    events, left_out = split_events(_read(args.events), boundaries)

    panels, files = {}, {}
    for region, (src, dst) in boundaries.items():
        members = [{k: r[k] for k in ("muni_id", "name", "role")}
                   for r in regions if r["region"] == region]
        members.sort(key=lambda m: m["role"] != "core")
        files[dst] = src.read_bytes()
        check_boundaries(json.loads(files[dst])["features"], {m["muni_id"] for m in members},
                         SNAPSHOTS.get(region, ()))
        rows = nr_rows(share, region)
        panels[region] = {"members": members, "nr": rows, "caveat": caveat_figures(rows),
                          "events": events[region]}
    files[args.out / "panels.json"] = (json.dumps({
        "first_year": FIRST_YEAR, "last_year": LAST_YEAR, "headline_start": HEADLINE_START,
        "caveat_years": [CAVEAT_FROM, CAVEAT_TO], "regions": panels,
    }, ensure_ascii=False, indent=1) + "\n").encode("utf-8")

    args.out.mkdir(parents=True, exist_ok=True)
    for path, body in files.items():
        path.write_bytes(body)
        event(log, "wrote", path=str(path), bytes=len(body))
    event(log, "events left out", count=len(left_out), kinds=sorted(NOT_DRAWN_KINDS),
          titles=[e["title"] for e in left_out])
    return 0


if __name__ == "__main__":
    sys.exit(main())
