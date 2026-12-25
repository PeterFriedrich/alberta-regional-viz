"""Build each region's member polygons for every year, 1997–2025.

docs/SPEC_phase1.md §"Phase 3" (decided 2026-12-06): the core-vs-ring line is
each year's real line; lines between two ring members are as of 2025.

- Core, year T = its 2025 polygon minus every piece it annexed after T, plus
  every piece it withdrew from after T.
- The ring member named in `data/boundary_pieces.csv` gets each piece back (or
  gives a withdrawn piece back) for the years before the piece took effect.
- A county's 2025 polygon is drawn without holes, so every city, town, village,
  summer village and First Nations reserve inside it is subtracted first.
- Edmonton also gets core-only snapshots for 1980 and 1982 (history; no
  numbers attach to them).

Every year's coverage is checked before anything is written: one polygon per
member, union unchanged from 2025, overlaps and gaps under OVERLAP_TOL_M2, and
each ring member's area change equal to the pieces it gets back. The output is
one GeoJSON per region in EPSG:4326, wound the way d3-geo reads it.

Usage:
    python src/build_boundaries.py [--raw data/raw/boundaries] [--out data/processed]
"""
import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pyproj
import shapely
from shapely.geometry import mapping, shape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsonlog import event, get_logger  # noqa: E402

log = get_logger("build_boundaries")

REPO = Path(__file__).resolve().parent.parent
FIRST_YEAR, LAST_YEAR = 1997, 2025
SNAPSHOTS = {"edmonton": (1980, 1982)}
GOA_LAYERS = [("goa_city", "CITY_CODE"), ("goa_town", "TOWN_CODE"),
              ("goa_specialized", "SPMUN_CODE"), ("goa_md_county", "MD_CODE")]
COUNTY_LAYERS = {"goa_specialized", "goa_md_county"}
ENCLOSED = ["city", "town", "village", "summer_village", "reserve"]
BASES = {"order", "statcan", "city_record", "adjacency"}
# {Edmonton layer annex_id: (date the layer prints, date the annexation took effect)}.
# O.C. 360/2018 set 2019-01-01 (City report CR_6544, eSCRIBE 9738, p. 2), as does
# StatCan 92F0009X, change 480049. The layer's date is before the Order was made.
LAYER_DATE_FIX = {"32": (date(2018, 6, 18), date(2019, 1, 1))}
# Measured 2026-12-08: after the county subtraction the GoA members overlap by
# 23 m² in all (Strathcona/Sturgeon), and coverage_clean moves no member by more
# than 20 m². 1000 m² is 50x that and 1/160 of the smallest piece (0.161 km²).
OVERLAP_TOL_M2 = 1000.0
# The pieces table records each clipped piece's area to 3 decimals (km²).
PIECE_TOL_KM2 = 0.002
# The 1980 snapshot: the city layer leaves out the North Saskatchewan River bed
# (12.6 km², ~200 m wide). Gap land within this distance of the 1980 city is the
# river inside it; the rest is river the 1982 annexation brought in.
RIVER_REACH_M = 150.0
SIMPLIFY_M = 20.0
DECIMALS = 5
# Rounding to 5 decimals moves a vertex at most half a step: 0.56 m in latitude
# here. So rounding moves an area by at most that times the perimeter.
ROUNDING_STEP_M = 0.56
# Parts smaller than this after rounding are clipping slivers, some of zero area.
MIN_PART_M2 = 100.0

_TO_3400 = pyproj.Transformer.from_crs(4326, 3400, always_xy=True)
_TO_4326 = pyproj.Transformer.from_crs(3400, 4326, always_xy=True)


def to_3400(geom):
    return shapely.transform(geom, lambda xy: np.column_stack(_TO_3400.transform(xy[:, 0], xy[:, 1])))


def to_4326(geom):
    return shapely.transform(geom, lambda xy: np.column_stack(_TO_4326.transform(xy[:, 0], xy[:, 1])))


class BuildError(Exception):
    pass


def year_in_force(effective: date) -> int:
    """First year whose July 1 falls on or after the effective date (SPEC §"Population basis")."""
    return effective.year if (effective.month, effective.day) <= (7, 1) else effective.year + 1


# --- the pieces table ----------------------------------------------------------

def load_pieces(path: Path) -> list[dict]:
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["year"] = int(r["year"])
        r["area_km2"] = float(r["area_km2"])
    return rows


def check_pieces_table(rows: list[dict], ring: dict[str, set[str]],
                       annexations: list[dict], cores: dict[str, str]) -> None:
    """Every piece names a ring member of its region and a source; every core
    annexation in annexations.csv has a piece in its year from the same loser."""
    bad = []
    for r in rows:
        key = (r["region"], r["layer_key"])
        if r["member"] not in ring.get(r["region"], ()):
            bad.append(f"{key}: {r['member']!r} is not a ring member of {r['region']}")
        if r["kind"] not in ("annex", "withdraw"):
            bad.append(f"{key}: kind {r['kind']!r}")
        if r["basis"] not in BASES or not r["source"].strip():
            bad.append(f"{key}: basis {r['basis']!r} / empty source")
        if r["effective"] and year_in_force(date.fromisoformat(r["effective"])) != r["year"]:
            bad.append(f"{key}: year {r['year']} but effective {r['effective']}")
    for a in annexations:
        region = next((reg for reg, core in cores.items() if core == a["gainer"]), None)
        if region is None:
            continue
        y = year_in_force(date.fromisoformat(a["effective"]))
        if not any(r["region"] == region and r["kind"] == "annex" and r["year"] == y
                   and r["member"] == a["loser"] for r in rows):
            bad.append(f"annexations.csv {a['effective']} {a['loser']} -> {a['gainer']}: no piece")
    if bad:
        raise BuildError("pieces table: " + "; ".join(bad))


def match_layer(rows: list[dict], layer: dict[tuple[str, str], tuple[str, int]],
                first_year: int) -> None:
    """`layer` maps (region, layer_key) to (kind, year) for every city-layer piece.
    A layer piece after `first_year` without a table row, or a row without its
    layer piece or with another kind or year, fails."""
    table = {(r["region"], r["layer_key"]): (r["kind"], r["year"]) for r in rows}
    bad = [f"{k}: in the layer, not the table" for k, (_, y) in layer.items()
           if y > first_year and k not in table]
    bad += [f"{k}: table {v}, layer {layer.get(k)}" for k, v in table.items() if layer.get(k) != v]
    if bad:
        raise BuildError("pieces vs city layer: " + "; ".join(bad))


# --- geometry ------------------------------------------------------------------

def polygonal(geom):
    """Drop the lines and points an overlay leaves where two edges touch."""
    parts = [g for g in shapely.get_parts(geom) if g.geom_type in ("Polygon", "MultiPolygon")]
    return shapely.union_all(parts) if parts else shapely.Polygon()


def members_in_year(base: dict, core: str, pieces: list[dict], year: int) -> dict:
    """Each member's polygon in `year`. `pieces` carry a clipped `geom`."""
    out = dict(base)
    for p in pieces:
        if p["year"] <= year:
            continue
        g, m = p["geom"], p["member"]
        if p["kind"] == "annex":
            out[core], out[m] = out[core].difference(g), out[m].union(g)
        else:
            out[core], out[m] = out[core].union(g), out[m].difference(g)
    return {m: polygonal(g) for m, g in out.items()}


def check_coverage(cov: dict, union_2025, tol_m2: float = OVERLAP_TOL_M2) -> None:
    bad = [f"{m}: {g.geom_type}, empty={g.is_empty}" for m, g in cov.items()
           if g.is_empty or g.geom_type not in ("Polygon", "MultiPolygon")]
    ms = sorted(cov)
    overlap = sum(cov[a].intersection(cov[b]).area
                  for i, a in enumerate(ms) for b in ms[i + 1:])
    if overlap > tol_m2:
        bad.append(f"members overlap by {overlap:.0f} m²")
    drift = shapely.union_all(list(cov.values())).symmetric_difference(union_2025).area
    if drift > tol_m2:
        bad.append(f"union differs from 2025's by {drift:.0f} m²")
    if bad:
        raise BuildError("; ".join(bad))


def check_returned_area(cov: dict, base: dict, core: str, pieces: list[dict], year: int,
                        tol_m2: float = OVERLAP_TOL_M2) -> None:
    """Each member's area in `year` minus its 2025 area equals the pieces it gets back."""
    expect = {m: 0.0 for m in cov}
    for p in pieces:
        if p["year"] > year:
            a = p["geom"].area * (1 if p["kind"] == "annex" else -1)
            expect[p["member"]] += a
            expect[core] -= a
    bad = {m: round(cov[m].area - base[m].area - e) for m, e in expect.items()
           if abs(cov[m].area - base[m].area - e) > tol_m2}
    if bad:
        raise BuildError(f"{year}: area change differs from the pieces (m²): {bad}")


def periods(by_year: dict[int, dict]) -> list[tuple[str, int, int, object]]:
    """(member, valid_from, valid_to, geom), merging consecutive years with equal geometry."""
    out = []
    for m in next(iter(by_year.values())):
        start = prev = None
        for y in sorted(by_year):
            g = by_year[y][m]
            if start is not None and shapely.equals_exact(g, by_year[prev][m], 0):
                prev = y
                continue
            if start is not None:
                out.append((m, start, prev, by_year[prev][m]))
            start = prev = y
        out.append((m, start, prev, by_year[prev][m]))
    return out


def d3_wound(geom):
    """d3-geo reads a clockwise exterior as the polygon (RFC 7946 is the reverse)."""
    return shapely.orient_polygons(geom, exterior_cw=True)


def signed_area(ring: list) -> float:
    """Shoelace area of a GeoJSON ring; negative = clockwise (x east, y north)."""
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:])) / 2


def is_d3_wound(geometry: dict) -> bool:
    polys = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    return all((signed_area(r) < 0) == (i == 0) for poly in polys for i, r in enumerate(poly))


# --- loading -------------------------------------------------------------------

def load_members(raw: Path, regions: list[dict]) -> dict:
    code = {r["fir_code"]: r["muni_id"] for r in regions}
    geoms, counties = {}, set()
    for stem, field in GOA_LAYERS:
        for f in json.loads((raw / f"{stem}.geojson").read_text())["features"]:
            m = code.get(f["properties"][field])
            if m:
                geoms[m] = shape(f["geometry"])
                if stem in COUNTY_LAYERS:
                    counties.add(m)
    missing = set(code.values()) - set(geoms)
    if missing:
        raise BuildError(f"members without a GoA polygon: {sorted(missing)}")
    enclosed = shapely.union_all([
        shape(f["geometry"]) for kind in ENCLOSED
        for f in json.loads((raw / f"goa_enclosed_{kind}.geojson").read_text())["features"]])
    removed = {}
    for m in counties:
        g = geoms[m].difference(enclosed)
        removed[m] = round((geoms[m].area - g.area) / 1e6, 2)
        geoms[m] = g
    event(log, "subtracted enclosed communities from counties", km2=removed)
    return geoms


def clean(region_members: list[str], geoms: dict) -> dict:
    arr = shapely.coverage_clean(np.array([geoms[m] for m in region_members], dtype=object))
    moved = {m: round(abs(a.area - geoms[m].area), 1) for m, a in zip(region_members, arr)}
    if max(moved.values()) > OVERLAP_TOL_M2:
        raise BuildError(f"coverage_clean moved a member by more than {OVERLAP_TOL_M2} m²: {moved}")
    return dict(zip(region_members, arr))


def edmonton_layer(raw: Path) -> list[dict]:
    out = []
    for f in json.loads((raw / "edmonton_annexations.geojson").read_text())["features"]:
        p = f["properties"]
        d = date.fromisoformat(p["annex_date"][:10])
        if str(p["annex_id"]) in LAYER_DATE_FIX:
            printed, effective = LAYER_DATE_FIX[str(p["annex_id"])]
            if d != printed:
                raise BuildError(f"Edmonton layer row {p['annex_id']} is dated {d}, not {printed}: "
                                 "recheck LAYER_DATE_FIX")
            event(log, "known publisher defect corrected", level=30,
                  annex_id=p["annex_id"], printed=d, effective=effective)
            d = effective
        out.append({"key": str(p["annex_id"]), "date": d, "year": year_in_force(d),
                    "kind": "withdraw" if p["annex_description"].startswith("Separation") else "annex",
                    "geom": to_3400(shape(f["geometry"]))})
    return sorted(out, key=lambda r: r["date"])


def calgary_layer(raw: Path) -> list[dict]:
    """One piece per Order: the layer splits Board Order 333/2007 into four rows."""
    groups = {}
    for f in json.loads((raw / "calgary_annexations.geojson").read_text())["features"]:
        p = f["properties"]
        kind = "annex" if p.get("year_annexed") else "withdraw"
        y = int(float(p.get("year_annexed") or p["year_withdrawn"]))
        groups.setdefault((p["description"], kind, y), []).append(
            to_3400(shape(f["geometry"])))
    return [{"key": k, "kind": kind, "year": y, "geom": shapely.union_all(gs)}
            for (k, kind, y), gs in groups.items()]


def attach_geoms(rows: list[dict], layer: list[dict], base: dict, core: str) -> list[dict]:
    """Clip each piece to the 2025 polygon it lies in and check its recorded area."""
    by_key = {r["key"]: r for r in layer}
    out, bad = [], []
    for r in rows:
        inside = core if r["kind"] == "annex" else r["member"]
        g = polygonal(by_key[r["layer_key"]]["geom"].intersection(base[inside]))
        if abs(g.area / 1e6 - r["area_km2"]) > PIECE_TOL_KM2:
            bad.append(f"{r['layer_key']}: {g.area / 1e6:.3f} km² in {inside}, table {r['area_km2']}")
        out.append({**r, "geom": g})
    if bad:
        raise BuildError("piece areas: " + "; ".join(bad))
    return out


def edmonton_snapshot(year: int, base_core, layer: list[dict]):
    """Edmonton's polygon in `year`: the 2025 polygon minus every later layer piece.
    The layer has no river bed, so for a year before the 1982 annexation the river
    strips outside that year's city are cut away too."""
    later = shapely.union_all([r["geom"] for r in layer if r["year"] > year])
    g = base_core.difference(later)
    if year >= 1982:
        return g

    def replay(upto):
        u = shapely.Polygon()
        for r in layer:
            if r["year"] <= upto:
                u = u.union(r["geom"]) if r["kind"] == "annex" else u.difference(r["geom"])
        return u

    gap = base_core.difference(replay(LAST_YEAR))
    outside = gap.difference(replay(year).buffer(RIVER_REACH_M))
    return g.difference(outside)


def build_region(region: str, members: list[str], core: str, geoms: dict,
                 rows: list[dict], layer: list[dict]) -> tuple[list[dict], dict]:
    base = clean(members, geoms)
    rows = [r for r in rows if r["region"] == region]
    match_layer(rows, {(region, r["key"]): (r["kind"], r["year"]) for r in layer}, FIRST_YEAR)
    pieces = attach_geoms(rows, layer, base, core)
    union_2025 = shapely.union_all(list(base.values()))
    years = range(FIRST_YEAR, LAST_YEAR + 1)
    states = {y: members_in_year(base, core, pieces, y) for y in years}
    for y, cov in states.items():
        try:
            check_coverage(cov, union_2025)
            check_returned_area(cov, base, core, pieces, y)
        except BuildError as e:
            raise BuildError(f"{region} {y}: {e}") from None
    # Simplify one coverage of faces (each 2025 member minus its pieces, and each
    # piece) once, then dissolve each year's members from it: shared edges stay
    # shared, and a member whose line never moved is the same in every year.
    faces = simplified_faces(base, core, pieces)
    out = {y: {m: round_4326(coverage_union_all(faces, owners(members, core, pieces, y), m))
               for m in members} for y in years}
    feats = [feature(m, "core" if m == core else "ring", a, b, "year_line", g)
             for m, a, b, g in periods(out)]
    stats = {"periods": len(feats)}
    for y in SNAPSHOTS.get(region, ()):
        g = edmonton_snapshot(y, base[core], layer)
        stats[f"core_{y}_km2"] = round(g.area / 1e6, 2)
        g = round_4326(shapely.simplify(g, SIMPLIFY_M, preserve_topology=True))
        feats.append(feature(core, "core", y, y, "snapshot", g))
    return feats, stats


def simplified_faces(base: dict, core: str, pieces: list[dict]) -> dict:
    """{face id: polygon}. A face id is a member id or ("piece", layer_key)."""
    inside = {}
    for p in pieces:
        inside.setdefault(core if p["kind"] == "annex" else p["member"], []).append(p["geom"])
    faces = {m: polygonal(g.difference(shapely.union_all(inside[m]))) if m in inside else g
             for m, g in base.items()}
    faces.update({("piece", p["layer_key"]): p["geom"] for p in pieces})
    ids = list(faces)
    arr = np.array([faces[i] for i in ids], dtype=object)
    if not shapely.coverage_is_valid(arr):
        arr = shapely.coverage_clean(arr)
    arr = shapely.coverage_simplify(arr, SIMPLIFY_M)
    return dict(zip(ids, arr))


def owners(members: list[str], core: str, pieces: list[dict], year: int) -> dict:
    """{face id: member} in `year`."""
    own = {m: m for m in members}
    for p in pieces:
        after = p["year"] > year
        if p["kind"] == "annex":
            own[("piece", p["layer_key"])] = p["member"] if after else core
        else:
            own[("piece", p["layer_key"])] = core if after else p["member"]
    return own


def coverage_union_all(faces: dict, own: dict, member: str):
    return shapely.coverage_union_all([g for i, g in faces.items() if own[i] == member])


def round_4326(geom):
    """To EPSG:4326, rounded vertex by vertex: equal vertices stay equal, so a
    shared edge stays shared. Slivers that collapse to a line are dropped, and
    the area this moves is checked."""
    rounded = shapely.transform(to_4326(geom), lambda xy: np.round(xy, DECIMALS))
    parts = shapely.get_parts(polygonal(shapely.make_valid(rounded)))
    out = shapely.union_all([g for g in parts if to_3400(g).area >= MIN_PART_M2])
    shift = abs(to_3400(rounded).area - geom.area)
    dropped = abs(to_3400(out).area - to_3400(rounded).area)
    if shift > ROUNDING_STEP_M * geom.length or dropped > OVERLAP_TOL_M2:
        raise BuildError(f"rounding moved {shift:.0f} m² (perimeter {geom.length:.0f} m); "
                         f"repair dropped {dropped:.0f} m²")
    return out


def feature(member, side, start, end, basis, geom) -> dict:
    return {"type": "Feature",
            "properties": {"member_id": member, "side": side, "valid_from": start,
                           "valid_to": end, "basis": basis},
            "geometry": mapping(d3_wound(geom))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", type=Path, default=REPO / "data/raw/boundaries")
    ap.add_argument("--out", type=Path, default=REPO / "data/processed")
    ap.add_argument("--regions", type=Path, default=REPO / "data/regions.csv")
    ap.add_argument("--pieces", type=Path, default=REPO / "data/boundary_pieces.csv")
    ap.add_argument("--annexations", type=Path, default=REPO / "data/annexations.csv")
    args = ap.parse_args(argv)

    with args.regions.open(newline="") as f:
        regions = list(csv.DictReader(f))
    with args.annexations.open(newline="") as f:
        annexations = list(csv.DictReader(f))
    cores = {r["region"]: r["muni_id"] for r in regions if r["role"] == "core"}
    ring = {}
    for r in regions:
        if r["role"] == "ring":
            ring.setdefault(r["region"], set()).add(r["muni_id"])
    rows = load_pieces(args.pieces)
    check_pieces_table(rows, ring, annexations, cores)

    geoms = load_members(args.raw, regions)
    layers = {"edmonton": edmonton_layer(args.raw), "calgary": calgary_layer(args.raw)}
    args.out.mkdir(parents=True, exist_ok=True)
    for region, core in cores.items():
        members = [r["muni_id"] for r in regions if r["region"] == region]
        feats, stats = build_region(region, members, core, geoms, rows, layers[region])
        path = args.out / f"boundaries_{region}.geojson"
        path.write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                   separators=(",", ":")) + "\n")
        event(log, "wrote boundaries", region=region, path=str(path),
              bytes=path.stat().st_size, **stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
