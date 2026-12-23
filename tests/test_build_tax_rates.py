"""Guards for src/build_tax_rates.py (Phase 2c, DECISIONS 2026-11-26)."""
import csv
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import build_tax_rates as btr  # noqa: E402

FIR_ROWS = list(csv.DictReader(open(REPO / "data/processed/fir_long.csv", newline="")))
REGIONS = list(csv.DictReader(open(REPO / "data/regions.csv", newline="")))
OUT = list(csv.DictReader(open(REPO / "data/processed/tax_rates.csv", newline="")))
YEARS = [y for y in range(btr.FIRST, btr.LAST + 1) if y not in btr.MISSING]


def test_committed_output_reproduces_from_fir_long():
    rows, folded = btr.build(FIR_ROWS, REGIONS)
    assert [{k: str(v) for k, v in r.items()} for r in rows] == OUT
    # The one absorbed code pooled at its member's rate (Entwistle, dissolved into Parkland).
    assert {(m, c, y) for m, c, y, _ in folded} == {("parkland", "0104", 2000)}


def test_every_member_side_and_region_has_every_year_and_class():
    have = {(r["level"], r["unit"], int(r["taxation_year"]), r["class"]) for r in OUT}
    units = [("member", r["muni_id"]) for r in REGIONS] + \
            [("side", "core"), ("side", "ring"), ("region", "region")]
    want = {(lvl, u, y, c) for lvl, u in units for y in YEARS for c in btr.CLASSES}
    assert {k for k in want if k[0] == "member"} <= have
    sides = {(r["region"], r["level"], r["unit"], int(r["taxation_year"]), r["class"])
             for r in OUT if r["level"] != "member"}
    assert len(sides) == 2 * 3 * len(YEARS) * len(btr.CLASSES)
    assert 2001 not in {int(r["taxation_year"]) for r in OUT}


def _pooled(val, region, unit, year, cls, basis):
    num = den = 0.0
    for r in REGIONS:
        if r["region"] != region or (unit != "region" and r["role"] != unit):
            continue
        old, new, eq_lines, tax_line = btr.CLASSES[cls]
        rate = val[(r["fir_code"], year, "MR_RATE", new)]
        base = (sum(btr.ea(val, r["fir_code"], year + 1, ln) or 0 for ln in eq_lines) if basis == "equalized"
                else val[(r["fir_code"], year, "MR_ASSESS", tax_line)])
        num, den = num + rate * base, den + base
    return num / den


def test_equalized_and_taxable_weights_agree_where_they_overlap():
    """The base switches from equalized (to 2024) to taxable (2025 on). In 2024, the
    one clean year where both exist, the two pooled rates agree within
    WEIGHT_SWITCH_TOL mills (max 0.126, Edmonton region NR). 2023 is not usable:
    FIR's 2023 MR(2) gives Strathcona a zero base in every class (DATA_ISSUES)."""
    val, _ = btr.index(FIR_ROWS)
    worst = 0.0
    for year in (2024,):
        for region in ("edmonton", "calgary"):
            for unit in ("core", "ring", "region"):
                for cls in btr.CLASSES:
                    gap = abs(_pooled(val, region, unit, year, cls, "equalized")
                              - _pooled(val, region, unit, year, cls, "taxable"))
                    worst = max(worst, gap)
    assert worst <= btr.WEIGHT_SWITCH_TOL, worst


def test_calgary_2001_ea_uses_the_residual_not_the_dropped_digit():
    """FIR's 2001 Calgary NR prints 1.62B (docs/DATA_ISSUES.md 2026-10-02). The
    taxation-2000 base must be on the PDF's scale: within 3% of the share series'
    Calgary nr_linear value for report 2001, which comes from the PDF."""
    pdf = next(float(r["core_value"]) for r in csv.DictReader(open(REPO / "data/processed/core_ring_share.csv"))
               if (r["region"], r["report_year"], r["basis"]) == ("calgary", "2001", "nr_linear"))
    w = next(float(r["weight"]) for r in OUT if (r["level"], r["unit"], r["taxation_year"], r["class"])
             == ("member", "calgary", "2000", "nr"))
    assert abs(w / pdf - 1) < 0.03, (w, pdf)


def test_weight_basis_switches_after_the_last_fir_ea_year():
    basis = {int(r["taxation_year"]): r["weight_basis"] for r in OUT}
    assert {y for y, b in basis.items() if b == "taxable"} == {2025, 2026}
    assert btr.EQ_LAST == 2024


def test_foothills_2024_uses_the_replacement_rates_not_schedule_mr():
    # FIR MR's 2024 Foothills rates imply a levy 1.6x (NR) / 2.0x (residential) what
    # K(1) says was levied (docs/DATA_ISSUES.md 2026-11-26).
    got = {r["class"]: float(r["mill_rate"]) for r in OUT
           if r["unit"] == "foothills" and r["taxation_year"] == "2024"}
    dash = next(float(r["nr_mill_rate"]) for r in csv.DictReader(
        open(REPO / "data/processed/dashboard_nr_rates.csv", newline=""))
        if r["muni_id"] == "foothills" and r["year"] == "2024")
    assert abs(got["nr"] - dash) < 5e-4
    mr = {(int(r["fir_year"]), r["line_code"]): float(r["value"]) for r in FIR_ROWS
          if r["fir_code"] == "0111" and r["schedule"] == "MR_RATE" and r["value"]}
    # Residential sits with its neighbours, not at MR's doubled 7.23 mills.
    lo, hi = sorted((mr[(2023, "10030")], mr[(2025, "10030")]))
    assert lo * 0.9 < got["residential"] < hi * 1.1, (got, lo, hi)
    assert mr[(2024, "10030")] > 2 * hi * 0.9  # MR still wrong upstream; drop the fix if not
    notes = [r for r in OUT if "Foothills 2024 rate replaced" in r["basis_note"]]
    assert {(r["unit"], r["class"]) for r in notes} == {
        (u, c) for u in ("foothills", "ring", "region") for c in btr.CLASSES}
    assert all(r["region"] == "calgary" and r["taxation_year"] == "2024" for r in notes)


def test_chestermere_2018_and_2020_use_the_bylaw_rates_not_schedule_mr():
    # FIR MR prints neither year's general municipal rate (docs/DATA_ISSUES.md
    # 2026-11-28): 2018 res 8.1641 / NR 15.3562 against Bylaw 013-18's 5.593784 /
    # 7.757934; 2020 NR 17.92031 is Bylaw 016-20's vacant-land sub-class rate.
    bylaw = {(2018, "residential"): 5.593784, (2018, "nr"): 7.757934, (2020, "nr"): 7.270527}
    got = {(int(r["taxation_year"]), r["class"]): float(r["mill_rate"]) for r in OUT
           if r["unit"] == "chestermere"}
    mr = {(int(r["fir_year"]), r["line_code"]): float(r["value"]) for r in FIR_ROWS
          if r["fir_code"] == "0356" and r["schedule"] == "MR_RATE" and r["value"]}
    line = {"residential": "10030", "nr": "10034"}
    for (y, cls), rate in bylaw.items():
        assert got[(y, cls)] == rate, (y, cls, got[(y, cls)])
        assert mr[(y, line[cls])] > 1.4 * rate  # MR still wrong upstream; drop the fix if not
    for y, cls in (2019, "residential"), (2019, "nr"), (2021, "nr"):  # the clean years keep MR
        assert got[(y, cls)] == mr[(y, line[cls])]
    notes = {(r["unit"], int(r["taxation_year"]), r["class"]) for r in OUT
             if "Chestermere 20" in r["basis_note"]}
    assert notes == {(u, y, c) for y, c in bylaw for u in ("chestermere", "ring", "region")}


def test_morinville_2021_and_stony_plain_2023_nr_use_the_bylaw_rates():
    # Bylaw 9/2021 main NR 8.349080 (MR prints the vacant NR sub-class rate, 11.851009);
    # Bylaw 2672/TAX/23 general municipal 5.7277 + protective services 2.7201 (MR
    # prints 5.47211, in no schedule) (docs/DATA_ISSUES.md 2026-12-01).
    bylaw = {("morinville", "0224", 2021): 8.34908, ("stony_plain", "0301", 2023): 8.4478}
    got = {(r["unit"], int(r["taxation_year"])): float(r["mill_rate"]) for r in OUT
           if r["level"] == "member" and r["class"] == "nr"}
    mr = {(r["fir_code"], int(r["fir_year"])): float(r["value"]) for r in FIR_ROWS
          if r["schedule"] == "MR_RATE" and r["line_code"] == "10034" and r["value"]}
    for (m, code, y), rate in bylaw.items():
        assert got[(m, y)] == rate, (m, y, got[(m, y)])
        assert abs(mr[(code, y)] / rate - 1) > 0.3  # MR still wrong upstream; drop the fix if not
        for n in (y - 1, y + 1):  # the neighbouring years keep MR, which their bylaws match
            assert got[(m, n)] == mr[(code, n)]
    notes = {(r["unit"], int(r["taxation_year"])) for r in OUT
             if r["class"] == "nr" and ("Morinville 2021" in r["basis_note"]
                                        or "Stony Plain 2023" in r["basis_note"])}
    assert notes == {(u, y) for _, _, y in bylaw for u in ("ring", "region")} | \
        {(m, y) for m, _, y in bylaw}


# A member's rate that sits >= RATE_SPIKE off the midpoint of its two neighbouring years
# is the shape of a sub-class rate filed as MR's main rate (Chestermere 2020 +140%,
# Morinville 2021 +39%, Stony Plain 2023 -37%, Foothills 2024 NR +44% before their
# fixes). Largest unflagged distance 24% (St. Albert residential 2008).
RATE_SPIKE = 0.30
# Every member's residential rate dips in 2008 (-17% to -34%), when the 2007 assessment
# boom reached the roll; Fort Saskatchewan's is the deepest. Not checked against a bylaw:
# Municipal Affairs' bylaw archive has nothing that old.
RATE_SPIKE_EXPLAINED = {("fort_saskatchewan", "residential", 2008)}


def test_no_member_rate_spikes_for_one_year():
    """Rates move, but a one-year jump that reverts is how MR's errors have looked.
    It cannot see an error in the first or last year, nor one that persists."""
    series = {}
    for r in OUT:
        if r["level"] == "member":
            series.setdefault((r["unit"], r["class"]), {})[int(r["taxation_year"])] = float(r["mill_rate"])
    hits = set()
    for (unit, cls), s in series.items():
        ys = sorted(s)
        for a, y, b in zip(ys, ys[1:], ys[2:]):
            if abs(s[y] / ((s[a] + s[b]) / 2) - 1) >= RATE_SPIKE:
                hits.add((unit, cls, y))
    assert hits == RATE_SPIKE_EXPLAINED


def test_small_business_base_is_pooled_into_nr_from_2025():
    # FIR MR files ~92% of Beaumont's 2025-2026 NR base under small business (10036) at
    # the 10034 rate; its 2025 bylaw has one NR class (docs/DATA_ISSUES.md 2026-11-29).
    # Devon's 10036 rate on a zero base is its residential rate and must not enter.
    mr = {(r["fir_code"], int(r["fir_year"]), r["schedule"], r["line_code"]): float(r["value"])
          for r in FIR_ROWS if r["schedule"] in ("MR_RATE", "MR_ASSESS") and r["value"]}
    got = {(r["unit"], int(r["taxation_year"])): r for r in OUT
           if r["level"] == "member" and r["class"] == "nr"}
    for y in (2025, 2026):
        main, sb = mr[("0019", y, "MR_ASSESS", "10034")], mr[("0019", y, "MR_ASSESS", "10036")]
        assert sb > 10 * main  # MR still splits it upstream; revisit the rule if not
        assert float(got[("beaumont", y)]["weight"]) == round(main + sb)
        assert float(got[("beaumont", y)]["mill_rate"]) == mr[("0019", y, "MR_RATE", "10034")]
        assert float(got[("devon", y)]["mill_rate"]) == mr[("0086", y, "MR_RATE", "10034")]
    codes = {c for r in REGIONS for c in [r["fir_code"], *(r.get("absorbed_fir_codes") or "").split("|")] if c}
    has_sb = {(c, y) for c in codes for y in range(btr.EQ_LAST + 1, btr.LAST + 1)
              if mr.get((c, y, "MR_ASSESS", "10036"))}
    assert has_sb == {("0019", 2025), ("0019", 2026)}  # a new member here needs a look
    noted = {(r["region"], r["unit"], int(r["taxation_year"])) for r in OUT
             if r["class"] == "nr" and "small-business column" in r["basis_note"]}
    assert noted == {(reg, u, y) for y in (2025, 2026)
                     for reg, u in [("edmonton", "beaumont"), ("edmonton", "ring"), ("edmonton", "region")]}


# Residential member-years where FIR Schedule K(1) disagrees with the built rate and
# the tax rate bylaws show MR is right (triage 2026-11-28, data/DATA.md §"FIR
# Schedule K(1)"): Chestermere's education levy was ~1 mill under everyone's
# (2009-2012); K(1) files part of residential in other columns (Rocky View,
# High River, Spruce Grove); Edmonton's K(1) still includes education (2021-2022).
K1_EXPLAINED = ({("chestermere", y) for y in range(2009, 2013)}
                | {("rocky_view", y) for y in (2021, 2022, 2023)}
                | {(m, y) for m in ("high_river", "spruce_grove", "edmonton") for y in (2021, 2022)})
# Largest unexplained distance from the year's median 0.46 mills (Devon 2009); smallest
# explained 0.67 (Spruce Grove 2022); a wrong MR rate so far 2.6 (Chestermere 2018).
K1_BAND = 0.55


def test_residential_rate_matches_fir_k1_levy_over_base():
    """K(1) residential taxes / equalized base (report T + 1) - built rate, per
    member-year, sits within K1_BAND mills of that year's median across both regions.
    The median absorbs the education requisition that K(1) carries through 2020.
    Levy and base sum over the member's absorbed codes, as the built rate pools them.
    Stops at EQ_LAST: on MR's 2025 taxable base Edmonton sits ~1 mill out because its
    K(1) residential includes apartments, which MR files under "Other" (10040)."""
    val, _ = btr.index(FIR_ROWS)
    built = {(r["unit"], int(r["taxation_year"])): float(r["mill_rate"]) for r in OUT
             if r["level"] == "member" and r["class"] == "residential"}
    hits, missing = set(), []
    for year in range(2009, btr.EQ_LAST + 1):
        gap = {}
        for r in REGIONS:
            codes = [r["fir_code"]] + [c for c in (r.get("absorbed_fir_codes") or "").split("|") if c]
            k1 = [val.get((c, year, "K1_TAX", "03910")) for c in codes]
            base = [btr.ea(val, c, year + 1, "08280") for c in codes]
            if k1[0] is None or base[0] is None:
                missing.append((r["muni_id"], year))
                continue
            gap[r["muni_id"]] = sum(k or 0 for k in k1) / sum(b or 0 for b in base) * 1000 \
                - built[(r["muni_id"], year)]
        med = statistics.median(gap.values())
        hits |= {(m, year) for m, g in gap.items() if abs(g - med) > K1_BAND}
    assert not missing, f"no K(1) residential or EA base: {missing}"
    assert hits == K1_EXPLAINED


# The City's own rate table (Assessment and Taxation, "City of Edmonton Tax Rates",
# COE_Historical_Tax_Rates.pdf, civic-docs-index id edmonton-historical-tax-rates-2026),
# municipal row, x1000. Independent of FIR Schedule MR and of the Regional Dashboard,
# and it covers the last year, which the spike check cannot see. The table starts at 2022.
EDMONTON_CITY_TABLE = {
    2022: {"residential": 6.9072, "nr": 21.0786},
    2023: {"residential": 7.0081, "nr": 20.8591},
    2024: {"residential": 7.6648, "nr": 22.6627},
    2025: {"residential": 7.6254, "nr": 24.2229},
    2026: {"residential": 7.7419, "nr": 25.2216},
}


def test_edmonton_rates_match_the_city_rate_table():
    got = {(int(r["taxation_year"]), r["class"]): float(r["mill_rate"]) for r in OUT
           if r["level"] == "member" and r["unit"] == "edmonton"}
    for year, rates in EDMONTON_CITY_TABLE.items():
        for cls, want in rates.items():
            assert abs(got[(year, cls)] - want) < 5e-5, (year, cls, got[(year, cls)], want)


def test_edmonton_to_ring_nr_rate_ratio_matches_upe01548():
    """UPE01548 Attachment 1 (2024-06-19, Attachment 6, W14): Edmonton's non-residential
    rate was 1.5 times the average rate of surrounding municipalities in 2010 and 2.3 times
    in 2022, "the average of all EMRB municipalities excluding Edmonton". A simple mean
    reproduces both only when the City's years are taxation years."""
    def ratio(year):
        rates = [(r["role"], float(r["mill_rate"])) for r in OUT
                 if r["region"] == "edmonton" and r["level"] == "member" and r["class"] == "nr"
                 and int(r["taxation_year"]) == year]
        ring = [rate for role, rate in rates if role == "ring"]
        assert len(ring) == 12, year
        return round(dict(rates)["core"] / statistics.mean(ring), 1)

    fits = [k for k in (-2, -1, 0, 1, 2) if (ratio(2010 + k), ratio(2022 + k)) == (1.5, 2.3)]
    assert fits == [0]
