"""src/fetch_boundaries.py: every member matches exactly one GoA polygon."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import fetch_boundaries as fb  # noqa: E402

CODES = {"0098": "edmonton", "0201": "leduc_county"}


def test_one_polygon_per_member_passes():
    fb.match_members(CODES, {"0098": ["goa_city"], "0201": ["goa_md_county"], "9999": ["goa_town"]})


@pytest.mark.parametrize("found, culprit", [
    ({"0098": ["goa_city"]}, "leduc_county"),                                         # missing
    ({"0098": ["goa_city", "goa_town"], "0201": ["goa_md_county"]}, "edmonton"),      # two layers
    ({"0098": ["goa_city", "goa_city"], "0201": ["goa_md_county"]}, "edmonton"),      # two in one layer
])
def test_missing_or_duplicate_member_fails(found, culprit):
    with pytest.raises(fb.FetchError, match=culprit):
        fb.match_members(CODES, found)


def test_bbox_spans_polygons_and_multipolygons():
    feats = [{"geometry": {"type": "Polygon", "coordinates": [[[0, 0], [2, 0], [2, 1], [0, 0]]]}},
             {"geometry": {"type": "MultiPolygon",
                           "coordinates": [[[[5, -3], [6, -3], [6, 4], [5, -3]]]]}}]
    assert fb.bbox(feats) == (0, -3, 6, 4)


def test_every_member_has_a_fir_code():
    codes = fb.member_codes(fb.REPO / "data/regions.csv")
    assert len(codes) == 21 and all(c.isdigit() and len(c) == 4 for c in codes)
