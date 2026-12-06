"""Fetch the Phase 3 boundary sources into data/raw/boundaries/.

docs/SPEC_phase1.md §"Phase 3" (decided 2026-12-06):
- the 2025 polygon of each of the 21 members in data/regions.csv, from the
  Government of Alberta map service (OGL-Alberta, EPSG:3400), matched by
  `fir_code` to the layer's `*_CODE`;
- every city, town, village, summer village and First Nations reserve within
  the ring counties' bounding box, which the build subtracts from the counties
  (ENCLOSED_LAYERS);
- Edmonton's annexation history (data.edmonton.ca c2wd-nyfn, OGL - City of
  Edmonton v1.0) and Calgary's (data.calgary.ca g9nd-fuwf, OGL - City of
  Calgary v2.1), both GeoJSON in EPSG:4326.

A member that matches no polygon, or more than one, fails the run.

Usage:
    python src/fetch_boundaries.py [--raw data/raw/boundaries]
"""
import argparse
import csv
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jsonlog import event, get_logger  # noqa: E402

log = get_logger("fetch_boundaries")

REPO = Path(__file__).resolve().parent.parent
GOA = "https://geospatial.alberta.ca/titan/rest/services/boundaries"
# (service/layer, code field, file stem)
GOA_LAYERS = [
    ("municipal_communities_public/MapServer/5", "CITY_CODE", "goa_city"),
    ("municipal_communities_public/MapServer/3", "TOWN_CODE", "goa_town"),
    ("municipal_boundary_public/MapServer/1", "SPMUN_CODE", "goa_specialized"),
    ("municipal_boundary_public/MapServer/3", "MD_CODE", "goa_md_county"),
]
CITY_LAYERS = {
    "edmonton_annexations": ("https://data.edmonton.ca/resource/c2wd-nyfn.geojson",
                             "Open Government Licence - City of Edmonton v1.0"),
    "calgary_annexations": ("https://data.calgary.ca/resource/g9nd-fuwf.geojson",
                            "Open Government Licence - City of Calgary v2.1"),
}
GOA_LICENCE = "Open Government Licence - Alberta"
# The MD/County and Specialized layers draw a county without holes: its polygon
# encloses the towns, villages, summer villages and First Nations reserves inside
# it (Tsuut'ina 145 inside Rocky View, Enoch 135 inside Parkland; measured
# 2026-12-06). The build subtracts these. Hamlets and urban service areas
# (Sherwood Park) are part of their county and are not fetched.
ENCLOSED_LAYERS = [
    ("municipal_communities_public/MapServer/5", "goa_enclosed_city"),
    ("municipal_communities_public/MapServer/3", "goa_enclosed_town"),
    ("municipal_communities_public/MapServer/1", "goa_enclosed_village"),
    ("municipal_communities_public/MapServer/2", "goa_enclosed_summer_village"),
    ("federal_indian_reserve/MapServer/0", "goa_enclosed_reserve"),
]


class FetchError(Exception):
    pass


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "alberta-regional-viz"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read()


def member_codes(regions_csv: Path) -> dict[str, str]:
    with regions_csv.open(newline="") as f:
        return {r["fir_code"]: r["muni_id"] for r in csv.DictReader(f)}


def bbox(features: list[dict]) -> tuple[float, float, float, float]:
    """Bounding box of GeoJSON (Multi)Polygon features."""
    xs, ys = [], []
    for ft in features:
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            for ring in poly:
                xs += [c[0] for c in ring]
                ys += [c[1] for c in ring]
    return min(xs), min(ys), max(xs), max(ys)


def match_members(codes: dict[str, str], found: dict[str, list[str]]) -> None:
    """`found` maps each fir_code to the layers it was found in. Every member needs exactly one."""
    bad = {codes[c]: found.get(c, []) for c in codes if len(found.get(c, [])) != 1}
    if bad:
        raise FetchError(f"members without exactly one GoA polygon: {bad}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--raw", type=Path, default=REPO / "data/raw/boundaries")
    ap.add_argument("--regions", type=Path, default=REPO / "data/regions.csv")
    args = ap.parse_args(argv)
    args.raw.mkdir(parents=True, exist_ok=True)

    codes = member_codes(args.regions)
    in_list = ",".join(f"'{c}'" for c in sorted(codes))
    manifest, found = [], {}

    def save(stem: str, url: str, body: bytes, licence: str, **extra):
        (args.raw / f"{stem}.geojson").write_bytes(body)
        manifest.append({"file": f"{stem}.geojson", "url": url, "licence": licence,
                         "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                         "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         **extra})

    county_features = []
    for layer, field, stem in GOA_LAYERS:
        url = f"{GOA}/{layer}/query?" + urllib.parse.urlencode({
            "where": f"{field} IN ({in_list})", "outFields": "*", "outSR": "3400",
            "returnGeometry": "true", "f": "geojson"})
        body = _get(url)
        gj = json.loads(body)
        if "features" not in gj:
            raise FetchError(f"{layer}: no features in response: {body[:300]!r}")
        crs = gj.get("crs", {}).get("properties", {}).get("name")
        if crs != "EPSG:3400":
            raise FetchError(f"{layer}: CRS {crs!r}, expected EPSG:3400")
        for ft in gj["features"]:
            found.setdefault(ft["properties"][field], []).append(stem)
        save(stem, url, body, GOA_LICENCE, code_field=field, features=len(gj["features"]))
        if stem in ("goa_specialized", "goa_md_county"):
            county_features += gj["features"]
    match_members(codes, found)

    envelope = ",".join(str(v) for v in bbox(county_features))
    for layer, stem in ENCLOSED_LAYERS:
        url = f"{GOA}/{layer}/query?" + urllib.parse.urlencode({
            "where": "1=1", "geometry": envelope, "geometryType": "esriGeometryEnvelope",
            "inSR": "3400", "spatialRel": "esriSpatialRelIntersects", "outFields": "*",
            "outSR": "3400", "returnGeometry": "true", "f": "geojson"})
        body = _get(url)
        gj = json.loads(body)
        if "features" not in gj:
            raise FetchError(f"{layer}: no features in response: {body[:300]!r}")
        if len(gj["features"]) >= 100000:
            raise FetchError(f"{layer}: hit the service's maxRecordCount")
        save(stem, url, body, GOA_LICENCE, features=len(gj["features"]))

    for stem, (base, licence) in CITY_LAYERS.items():
        url = base + "?" + urllib.parse.urlencode({"$limit": 50000})
        body = _get(url)
        n = len(json.loads(body)["features"])
        if n >= 50000:
            raise FetchError(f"{stem}: {n} features hit the page limit")
        save(stem, url, body, licence, features=n)

    (args.raw / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    event(log, "wrote boundaries", raw=str(args.raw),
          files={m["file"]: m["features"] for m in manifest})
    return 0


if __name__ == "__main__":
    sys.exit(main())
