"""build_share_series and fetch_equalized on synthetic inputs, plus the
UPE01548 reproduction check on the real processed file when it exists."""
import csv
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import build_share_series as bss  # noqa: E402
import fetch_equalized as fe  # noqa: E402


def regions(tmp_path, rows):
    p = tmp_path / "regions.csv"
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["muni_id", "name", "region", "role", "eq_aliases",
                                          "member_basis", "notes"])
        w.writeheader()
        for r in rows:
            w.writerow({"name": r[0], "member_basis": "test", "notes": "",
                        "muni_id": r[0], "region": r[1], "role": r[2], "eq_aliases": r[3]})
    return bss.load_regions(p)


def long(year, name, **vals):
    return [{"report_year": str(year), "muni_name_raw": name, "class": c, "value": str(v),
             "page": "1"} for c, v in vals.items()]


REGION = [("core", "r", "core", "CORE CITY"),
          ("ring", "r", "ring", "RING COUNTY|RING NO. 31 M.D. OF")]


def test_shares_per_basis_and_old_alias(tmp_path):
    reg = regions(tmp_path, REGION)
    rows = (long(2014, "Core City", nr=60, nr_linear=10, nr_railway=0, me=0)
            + long(2014, "Ring No. 31, M.D. Of", nr=40, nr_linear=10, nr_railway=0, me=100))
    found, years = bss.member_values(rows, reg)
    s = {r["basis"]: r["core_share"] for r in bss.shares(found, years, reg)}
    assert s == {"nr": 0.6, "nr_linear": round(70 / 120, 6), "nr_all": round(70 / 220, 6)}


def test_old_class_set_uses_old_bases(tmp_path):
    reg = regions(tmp_path, REGION)
    rows = (long(2003, "Core City", nr_incl_railway=60, nr_linear=10, me=0, residential_incl_farmland=5)
            + long(2003, "Ring County", nr_incl_railway=40, nr_linear=10, me=100, residential_incl_farmland=5))
    found, years = bss.member_values(rows, reg)
    out = {r["basis"]: r for r in bss.shares(found, years, reg)}
    assert out["nr"]["core_share"] == 0.6 and "railway" in out["nr"]["basis_note"]
    assert out["nr_all"]["core_share"] == round(70 / 220, 6)
    assert "railway" not in out["nr_linear"]["basis_note"]


def test_mixed_class_sets_in_one_year_fail(tmp_path):
    reg = regions(tmp_path, REGION)
    rows = long(2003, "Core City", nr_incl_railway=1) + long(2003, "Ring County", nr=1)
    found, years = bss.member_values(rows, reg)
    with pytest.raises(bss.BuildError, match="mix"):
        bss.shares(found, years, reg)


def test_part_alias_is_summed_and_a_plain_duplicate_still_fails(tmp_path):
    reg = regions(tmp_path, [("core", "r", "core", "CORE CITY|+CORE CITY (PART II)"),
                             ("ring", "r", "ring", "RING COUNTY")])
    rows = (long(1998, "Core City", nr_incl_railway=60) + long(1998, "Core City (Part II)", nr_incl_railway=5)
            + long(1998, "Ring County", nr_incl_railway=35))
    found, _ = bss.member_values(rows, reg)
    assert found[(1998, "core")]["nr_incl_railway"] == 65
    twice = rows + [{**r, "page": "2"} for r in long(1998, "Core City (Part II)", nr_incl_railway=5)]
    with pytest.raises(bss.BuildError, match="matched twice"):
        bss.member_values(twice, reg)


def test_two_parts_in_one_year_are_summed_but_two_spellings_of_one_part_fail(tmp_path):
    reg = regions(tmp_path, [("core", "r", "core", "CORE CITY"),
                             ("ring", "r", "ring", "RING COUNTY|+VILLAGE OF A|+A|+VILLAGE OF B")])
    rows = (long(1998, "Core City", nr_incl_railway=60) + long(1998, "Ring County", nr_incl_railway=30)
            + long(1998, "Village of A", nr_incl_railway=4) + long(1998, "Village of B", nr_incl_railway=6))
    found, _ = bss.member_values(rows, reg)
    assert found[(1998, "ring")]["nr_incl_railway"] == 40
    with pytest.raises(bss.BuildError, match="matched twice"):
        bss.member_values(rows + long(1998, "A", nr_incl_railway=4), reg)


def test_missing_member_fails(tmp_path):
    reg = regions(tmp_path, REGION)
    rows = long(2014, "Core City", nr=1) + long(2015, "Core City", nr=1) + long(2015, "Ring County", nr=1)
    with pytest.raises(bss.BuildError, match=r"\(2014, 'ring'\)"):
        bss.member_values(rows, reg)


def test_alias_matching_two_rows_fails(tmp_path):
    reg = regions(tmp_path, [("core", "r", "core", "CORE CITY"),
                             ("ring", "r", "ring", "RING COUNTY|RING")])
    rows = long(2014, "Core City", nr=1) + long(2014, "Ring County", nr=1) + long(2014, "Ring", nr=2)
    with pytest.raises(bss.BuildError, match="matched twice"):
        bss.member_values(rows, reg)


def test_alias_shared_by_two_members_fails(tmp_path):
    with pytest.raises(bss.BuildError, match="used by both"):
        regions(tmp_path, [("a", "r", "core", "X"), ("b", "r", "ring", "Y|X")])


def test_fetch_duplicate_year_and_vanished_year():
    pkg = {"resources": [{"name": "Provincial 2020 equalized assessment report "},
                         {"name": "Something else"},
                         {"name": "Provincial 2021 Equalized Assessment Report"}]}
    new = fe.PACKAGES["2368-657x"]
    assert sorted(fe.report_resources(pkg, new)) == [2020, 2021]
    old = {"resources": [{"name": "2008 equalized assessment report"}]}
    assert sorted(fe.report_resources(old, fe.PACKAGES["1844032"])) == [2008]
    with pytest.raises(fe.FetchError, match="2021"):
        fe.report_resources({"resources": [{"name": "2021 equalized assessment report"}]},
                            fe.PACKAGES["1844032"], fe.report_resources(pkg, new))
    with pytest.raises(fe.FetchError, match="two resources"):
        fe.report_resources({"resources": pkg["resources"] * 2}, new)
    with pytest.raises(fe.FetchError, match="no longer listed"):
        fe.check_no_year_vanished({2021: {}}, {"files": [{"report_year": 2020}, {"report_year": 2021}]})


SERIES = REPO / "data/processed/core_ring_share.csv"


def _series():
    with SERIES.open() as f:
        return {(r["region"], int(r["report_year"]), r["basis"]): r for r in csv.DictReader(f)}


def _fir_shares():
    """{(region, report_year, basis): core share} built from the committed fir_long.csv
    the way fill_from_fir does, for any year FIR covers."""
    v = {}
    for r in csv.DictReader(open(REPO / "data/processed/fir_long.csv", newline="")):
        if r["schedule"] == "EA" and r["line_code"] in bss.FIR_CLASSES and r["value"]:
            k = (int(r["fir_year"]), r["muni_id"], bss.FIR_CLASSES[r["line_code"]])
            v[k] = v.get(k, 0) + round(float(r["value"]))
    reg = list(csv.DictReader(open(REPO / "data/regions.csv", newline="")))
    out = {}
    for y in {k[0] for k in v}:
        for region in {r["region"] for r in reg}:
            members = [r for r in reg if r["region"] == region]
            core = next(r["muni_id"] for r in members if r["role"] == "core")
            for basis, classes in bss.BASES.items():
                val = {r["muni_id"]: sum(v.get((y, r["muni_id"], c), 0) for c in classes)
                       for r in members}
                out[(region, y, basis)] = val[core] / sum(val.values())
    return out


def test_reproduces_upe01548():
    """City of Edmonton UPE01548 (2024-06-19, p. 5): Edmonton's share of the region's
    non-residential assessment fell from 72% (2008) to 60% (2022), 13 EMRB members,
    on the NR + linear basis (docs/SCOPE_candidates.md §"Spike").

    The City's years fit as ASSESSMENT years (report year - 2, the province's own
    wording: "2024 equalized assessment" <- "2022 assessment year"). Worst error over
    both anchors: +1 (taxation year) 3.8 pp, +2 0.48 pp, +3 1.0 pp. The 72% point is
    report 2010, filled from FIR (docs/ASSUMPTIONS.md A4), hence the 0.6 pp tolerance:
    0.5 for the City's rounding plus FIR's revised vintage."""
    s = _series()

    def worst(offset):
        return max(abs(float(s[("edmonton", label + offset, "nr_linear")]["core_share"]) - anchor)
                   for label, anchor in ((2008, 0.72), (2022, 0.60)))

    errors = {k: worst(k) for k in (1, 2, 3)}
    assert min(errors, key=errors.get) == 2, errors
    assert errors[2] <= 0.006, errors


def test_2024_report_matches_the_city_table_to_the_dollar():
    """City of Edmonton FCS02483 Attachment 1, Table 2 (2024-06-19, eSCRIBE 226115), labelled
    "2022 Assessment Year" and sourced to the 2024 Equalized Assessment Report. So the City's
    "2022" is report year - 2, and its non-residential class includes linear property."""
    s = _series()
    city = {"nr_linear": (40_883_637_167, 27_027_300_480),
            "nr_all": (41_754_489_481, 45_455_700_670)}
    for basis, (edmonton, rest_of_region) in city.items():
        r = s[("edmonton", 2024, basis)]
        assert (int(r["core_value"]), int(r["ring_value"])) == (edmonton, rest_of_region), basis
        assert int(r["taxation_year"]) == 2023


def test_every_year_matches_the_citys_share_slide():
    """City of Edmonton FCS02483 presentation, slide 19 (2024-06-19, eSCRIBE 226116): Edmonton's
    share of regional non-residential assessment, as printed, by assessment year (report - 2)."""
    s = _series()
    printed = dict(zip(range(2008, 2023), (72, 71, 71, 68, 69, 68, 66, 65, 64, 63, 63, 62, 61, 60, 60)))
    ours = {y: round(100 * float(s[("edmonton", y + 2, "nr_linear")]["core_share"])) for y in printed}
    assert ours == printed


def test_only_the_scanned_years_are_filled_from_fir():
    """Report years 2008-2010 come from FIR's EA schedule and say so; every other
    year is the PDF. A filled row's values are FIR's own."""
    s = _series()
    fir_years = {y for (_, y, _), r in s.items() if r["source"] == "fir_ea"}
    assert fir_years == bss.FIR_FILL == {2008, 2009, 2010}
    assert {r["source"] for r in s.values()} == {"pdf", "fir_ea"}
    fir = _fir_shares()
    for (region, y, basis), r in s.items():
        assert ("FIR EA schedule" in r["basis_note"]) == (y in bss.FIR_FILL)
        if y in bss.FIR_FILL:
            assert abs(float(r["core_share"]) - fir[(region, y, basis)]) < 1e-6


def test_fir_fill_is_within_the_accepted_seam_gap():
    """docs/ASSUMPTIONS.md A4: FIR is a revised vintage, accepted for 2008-2010 because
    next to the gap it sits within 0.3 pp of the PDF series on every basis (max
    0.21 pp, Edmonton nr_all 2011, measured 2026-10-19)."""
    s, fir = _series(), _fir_shares()
    for y in (min(bss.FIR_FILL) - 1, max(bss.FIR_FILL) + 1):
        for region in ("edmonton", "calgary"):
            for basis in bss.BASES:
                assert s[(region, y, basis)]["source"] == "pdf"
                gap = abs(fir[(region, y, basis)] - float(s[(region, y, basis)]["core_share"]))
                assert gap <= 0.003, (region, y, basis, gap)


def test_capped_reports_understate_the_core():
    """docs/ASSUMPTIONS.md A2: the 1998-1999 reports are printed "capped" and the
    2000 report is not. Across that boundary each core's NR grew far faster than its
    ring (Edmonton 19.7% vs 9.0%, Calgary 44.0% vs 15.9%, measured 2026-11-20,
    docs/FINDINGS_equalization_basis_2026-11-20.md), so the capped years are not on
    the later basis. Red here means the 1998-1999 values changed: re-run the audit."""
    s = _series()
    for region in ("edmonton", "calgary"):
        a, b = s[(region, 1999, "nr")], s[(region, 2000, "nr")]
        core = int(b["core_value"]) / int(a["core_value"]) - 1
        ring = int(b["ring_value"]) / int(a["ring_value"]) - 1
        assert core - ring >= 0.08, (region, core, ring)


def test_capped_years_say_so_in_basis_note():
    """Decision 2026-11-25: the capped 1998-1999 reports stay in the series, and every
    row of theirs (both regions, every basis) says it is capped; no other row does."""
    s = _series()
    capped = {k for k, r in s.items() if "capped (1998-1999 reports)" in r["basis_note"]}
    want = {k for k in s if k[1] in (1998, 1999)}
    assert len(want) == 2 * 2 * len(bss.BASES)
    assert capped == want


def _fir_row(year, muni, line, value):
    return {"fir_year": str(year), "muni_id": muni, "schedule": "EA", "line_code": line,
            "value": str(value)}


def test_fill_from_fir_adds_the_fill_years_and_sums_absorbed_rows(tmp_path):
    reg = regions(tmp_path, REGION)
    found, years = bss.member_values(long(2007, "Core City", nr=10) + long(2011, "Core City", nr=10)
                                     + long(2007, "Ring County", nr=5) + long(2011, "Ring County", nr=5),
                                     reg)
    rows = [_fir_row(y, m, "08275", 7) for y in (2008, 2009, 2010) for m in ("core", "ring")]
    rows += [_fir_row(2009, "ring", "08275", 2), _fir_row(2009, "ring", "08290", ""),
             {**_fir_row(2009, "ring", "08275", 99), "schedule": "D"}]
    assert bss.fill_from_fir(found, years, rows, reg) == list(range(2007, 2012))
    assert found[(2009, "ring")] == {"nr": 9}
    out = bss.shares(found, list(range(2007, 2012)), reg)
    assert {r["report_year"] for r in out if r["source"] == "fir_ea"} == {2008, 2009, 2010}


def test_fill_from_fir_refuses_overlap_missing_members_and_gaps(tmp_path):
    reg = regions(tmp_path, REGION)
    both = [_fir_row(y, m, "08275", 7) for y in (2008, 2009, 2010) for m in ("core", "ring")]
    found, years = bss.member_values(long(2008, "Core City", nr=1) + long(2008, "Ring County", nr=1), reg)
    with pytest.raises(bss.BuildError, match="have PDF data"):
        bss.fill_from_fir(found, years, both, reg)
    found, years = bss.member_values(long(2007, "Core City", nr=1) + long(2007, "Ring County", nr=1), reg)
    with pytest.raises(bss.BuildError, match="members not in FIR EA"):
        bss.fill_from_fir(found, years, [r for r in both if r["muni_id"] == "core"], reg)
    found, years = bss.member_values(long(2005, "Core City", nr=1) + long(2005, "Ring County", nr=1), reg)
    with pytest.raises(bss.BuildError, match=r"neither the PDFs nor FIR_FILL: \[2006, 2007\]"):
        bss.fill_from_fir(found, years, both, reg)


def test_fir_corrections_are_in_the_committed_series():
    """The four kept-as-printed anomalies are corrected from FIR's EA schedule
    (DECISIONS 2026-10-02, superseding 2026-09-28's "kept as printed"): Airdrie
    NR (taxation 2016) moves Calgary nr by -1.9 pp, Sturgeon NR (2000) moves
    Edmonton nr by +2.4 pp. Each corrected row names what was printed."""
    with SERIES.open() as f:
        rows = {(r["region"], int(r["taxation_year"]), r["basis"]): r for r in csv.DictReader(f)}
    assert abs(float(rows[("calgary", 2016, "nr")]["core_share"]) - 0.9187) <= 0.0005
    # 0.7619 until 2026-10-02, when Entwistle and Wabamun were summed into Parkland.
    assert abs(float(rows[("edmonton", 2000, "nr")]["core_share"]) - 0.7601) <= 0.0005
    assert "airdrie nr (printed 0)" in rows[("calgary", 2016, "nr")]["basis_note"]
    assert "sturgeon nr_incl_railway (printed 647,603,090)" in rows[("edmonton", 2000, "nr")]["basis_note"]
    assert "corrected" not in rows[("edmonton", 2001, "nr")]["basis_note"]


def test_corrections_table_carries_firs_values():
    """data/corrections.csv holds FIR's value for each class, from the committed
    fir_long.csv, and keeps a different printed value alongside."""
    fir = {}  # keyed on schedule too: line codes repeat across schedules
    for r in csv.DictReader(open(REPO / "data/processed/fir_long.csv", newline="")):
        fir[(int(r["fir_year"]), r["muni_id"], r["schedule"], r["line_code"])] = int(float(r["value"] or 0))
    rows = list(csv.DictReader(open(REPO / "data/corrections.csv", newline="")))
    assert len(rows) == 6
    for c in rows:
        y = int(c["report_year"])
        # Corrections replace equalized-assessment classes, so FIR Schedule EA.
        assert int(c["corrected_value"]) == sum(fir[(y, c["muni_id"], "EA", line)]
                                                for line in c["fir_lines"].split("+"))
        assert int(c["corrected_value"]) != int(c["printed_value"]) and c["evidence"]


def test_apply_corrections_replaces_and_refuses_a_stale_printed_value(tmp_path):
    reg = regions(tmp_path, REGION)
    found, _ = bss.member_values(long(2014, "Core City", nr=60) + long(2014, "Ring County", nr=0), reg)
    fix = [{"report_year": "2014", "muni_id": "ring", "class": "nr",
            "printed_value": "0", "corrected_value": "40"}]
    assert bss.apply_corrections(found, fix) == {(2014, "ring", "nr"): 0}
    assert found[(2014, "ring")]["nr"] == 40
    with pytest.raises(bss.BuildError, match="expects printed"):
        bss.apply_corrections(found, fix)  # the value is now 40, not the printed 0


CONT = [("core", "r", "core", "CORE CITY"), ("ring", "r", "ring", "RING COUNTY"),
        ("other", "r", "ring", "OTHER TOWN")]


def cont_rows(ring_nr, other_nr=100):
    """One report year per ring value; core 1000, zero linear/railway/M&E."""
    rows = []
    for i, v in enumerate(ring_nr):
        y = 2011 + i
        for name, nr in (("Core City", 1000), ("Ring County", v), ("Other Town", other_nr)):
            rows += long(y, name, nr=nr, nr_linear=0, nr_railway=0, nr_cogen_me=0, me=0)
    return rows


@pytest.mark.parametrize("ring_nr, year, why", [
    ([100, 250, 105, 110], 2012, "spiked and reverted"),
    ([100, 0, 105, 110], 2012, "dropped to zero"),
    ([100, 105, 110, 250], 2014, "jumped in the newest year"),
])
def test_continuity_flags_an_anomaly(tmp_path, monkeypatch, ring_nr, year, why):
    reg = regions(tmp_path, CONT)
    found, years = bss.member_values(cont_rows(ring_nr), reg)
    monkeypatch.setattr(bss, "KNOWN_ANOMALIES", set())
    with pytest.raises(bss.BuildError, match=f"\\({year}, 'ring'\\).*{why}"):
        bss.check_continuity(found, years, reg)
    monkeypatch.setattr(bss, "KNOWN_ANOMALIES", {(year, "ring")})
    bss.check_continuity(found, years, reg)   # known: logged, not raised


def test_continuity_passes_steady_growth_and_small_members(tmp_path, monkeypatch):
    reg = regions(tmp_path, CONT)
    monkeypatch.setattr(bss, "KNOWN_ANOMALIES", set())
    # +30% a year stays under SPIKE_DEV; a step up that holds is not a revert.
    for ring in ([100, 130, 169, 220], [100, 100, 250, 260]):
        found, years = bss.member_values(cont_rows(ring), reg)
        bss.check_continuity(found, years, reg)
    # A 1-unit member tripling moves the share far less than MIN_SHARE_PP.
    found, years = bss.member_values(cont_rows([100, 100, 100, 100], other_nr=1), reg)
    found[(2012, "other")]["nr"] = 3
    bss.check_continuity(found, years, reg)
    # The core is never flagged: its movement is what the share measures.
    found, years = bss.member_values(cont_rows([100, 100, 100, 100]), reg)
    found[(2012, "core")]["nr"] = 2000
    bss.check_continuity(found, years, reg)


def test_continuity_fails_on_a_known_anomaly_that_no_longer_fires(tmp_path, monkeypatch):
    reg = regions(tmp_path, CONT)
    found, years = bss.member_values(cont_rows([100, 105, 110, 115]), reg)
    monkeypatch.setattr(bss, "KNOWN_ANOMALIES", {(2012, "ring")})
    with pytest.raises(bss.BuildError, match="no longer fire.*2012, 'ring'"):
        bss.check_continuity(found, years, reg)


LONG = REPO / "data/processed/equalized_long.csv"
# Absorbed: dissolved into a member, summed in as a part (decision 8).
# NOT_MEMBER: every other municipality that stops appearing before the newest
# report, as vanished_names() normalizes it (dissolved into, or renamed to, a
# non-member).
ABSORBED = {"BLACKIE": "foothills", "ENTWISTLE": "parkland", "WABAMUN": "parkland",
            "NEW SAREPTA": "leduc_county"}
NOT_MEMBER = {
    "BADLANDS", "BARON", "BIRCH HILL", "BLACK DIAMOND", "BOTHA", "BURDETT", "CAROLINE",
    "CEREAL", "CROWSNEST PAS", "DERWENT", "DEWBERRY", "EAST PEACE", "EDMONTON BEACH",
    "EVANSBURG", "FERINTOSH", "GADSBY", "GALAHAD", "GLEICHEN", "GRANDE CACHE", "GRANUM",
    "HALKIRK", "HILLSPRING", "HYTHE", "JASPER MUNCIPALITY", "JASPER PARK", "JASPER TOWNSITE",
    "KINUSO", "LAKELAND", "LAVOY", "MIRROR", "NAKAMUM PARK", "NEW NORWAY", "NEW RAINBOW LAKE",
    "NOT REDWOOD MEADOWS INCORPORATED TOWNSITE REDWOOD MEADOWS ADMIN SOC", "PLAMOND",
    "PLAMONDON", "REDWOOD MEADOWS", "REG MUN WOOD BUFFALO", "SANGUDO", "STROME", "TILLEY",
    "TORRINGTON", "TOWNSITE REDWOOD MEADOWS", "TURNER VALLEY", "WAKATENAU", "WANHAM",
    "WARSPITE", "WHITE GULL", "WILLINGDON", "YOUNGSTON",
    "",  # Improvement District No. 349 (dissolved into the M.D. of Bonnyville, 2021)
}


def vanished_names(rows, regions):
    """Names last printed before the newest report, minus rows a member's
    alias or part already matches. Type words are stripped so "Village of X" and "X" are one name."""
    def key(s):
        s = re.sub(r"\b(CITY|TOWN|VILLAGE|SUMMER VILLAGE|S V|SV|COUNTY|MUNICIPAL DISTRICT|M D|MD|"
                   r"SPECIAL AREAS?|IMPROVEMENT DISTRICT|I D|OF|NO|THE|REG MUN|"
                   r"REGIONAL MUNICIPALITY|MUNICIPALITY|AND)\b", " ", s.upper().replace(".", " "))
        return " ".join(re.sub(r"[^A-Z ]", " ", s).split())
    aliases = {a for r in regions for a in r["aliases"]}
    last = {}
    for r in rows:
        if bss.norm(r["muni_name_raw"]) in aliases:
            continue
        k = key(r["muni_name_raw"])
        last[k] = max(last.get(k, 0), int(r["report_year"]))
    newest = max(last.values())
    return {k for k, y in last.items() if y < newest}


def test_members_are_the_two_boards_published_lists():
    """The province's page of both boards' members, read 2026-12-29; emrb.ca gives the
    same 13 (docs/FINDINGS_member_lists_2026-12-29.md)."""
    got = {}
    for r in bss.load_regions(REPO / "data/regions.csv"):
        got.setdefault((r["region"], r["role"]), set()).add(r["name"])
    assert got == {
        ("edmonton", "core"): {"City of Edmonton"},
        ("edmonton", "ring"): {
            "City of Beaumont", "City of Fort Saskatchewan", "City of Leduc", "City of St. Albert",
            "City of Spruce Grove", "Strathcona County", "Leduc County", "Parkland County",
            "Sturgeon County", "Town of Devon", "Town of Morinville", "Town of Stony Plain"},
        ("calgary", "core"): {"City of Calgary"},
        ("calgary", "ring"): {
            "City of Airdrie", "City of Chestermere", "Town of Cochrane", "Foothills County",
            "Town of High River", "Town of Okotoks", "Rocky View County"},
    }


def test_every_vanished_municipality_is_classified():
    """A municipality that dissolves into a member must be summed into it
    (decision 8). Phase 1 missed four until 2026-10-02 (Edmonton nr -0.22 pp in
    1998). A new report year that drops a municipality fails here until it is
    classified."""
    if not LONG.exists():
        # Gitignored (4 MB); it is rebuilt only locally, which is where this can fire.
        pytest.skip("no data/processed/equalized_long.csv (run src/parse_equalized.py)")
    regions = bss.load_regions(REPO / "data/regions.csv")
    rows = list(csv.DictReader(LONG.open()))
    assert vanished_names(rows, regions) == NOT_MEMBER


def test_the_member_file_sums_to_the_share_series():
    """Both committed outputs come from one build: every side, year and basis."""
    proc = REPO / "data/processed"
    sums = {}
    for r in csv.DictReader((proc / "member_assessment.csv").open()):
        for basis in bss.BASES:
            if r["class"] in bss.BASES[basis] + bss.OLD_BASES[basis]:
                k = (r["region"], r["report_year"], basis, r["role"])
                sums[k] = sums.get(k, 0) + int(r["value"])
    want = {}
    for r in csv.DictReader((proc / "core_ring_share.csv").open()):
        for side in ("core", "ring"):
            want[(r["region"], r["report_year"], r["basis"], side)] = int(r[f"{side}_value"])
    assert sums == want


def test_absorbed_villages_are_parts_of_their_member_and_in_the_crosswalk():
    regions = bss.load_regions(REPO / "data/regions.csv")
    by_id = {r["muni_id"]: r for r in regions}
    for village, mid in ABSORBED.items():
        assert any(village in p for p in by_id[mid]["parts"]), (village, mid)
    xw = {(r["muni_id"], r["csd_name"].upper()) for r in csv.DictReader((REPO / "data/csd_crosswalk.csv").open())
          if r["relation"] == "absorbed"}
    assert xw == {(m, v) for v, m in ABSORBED.items()}
