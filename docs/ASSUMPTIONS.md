# Assumptions log

An index of the premises a published number rests on that no guard proves.
Use it to come back to an assumption, and check it before scoping an audit.
**The evidence lives in the doc each row points to.** A row holds no figures
of its own, so it can't drift from that doc. Only the rough size is kept here,
and only for ranking.

Rules:
- **Add a row when a number starts depending on something unproven.** That
  includes a "looks like" or "probably" inference written in `data/DATA.md`.
- **Update a row in place when its status changes.** A row a test now proves
  becomes `VERIFIED`, with the test ID.
- **Keep the pointer live.** When the evidence moves, move the pointer too.

Status values:
- `SUPPORTED`: the evidence agrees, but doesn't cover every year or member the
  row applies to.
- `UNVERIFIED`: taken on trust.
- `ACCEPTED`: known to be off by a measured amount, and used anyway by decision.
- `VERIFIED`: a guard proves it.

| ID | Assumption | Status | If wrong (rough size) | Evidence and test |
|----|------------|--------|-----------------------|-------------------|
| A1 | `taxation_year = report_year − 1` | SUPPORTED | Every point shifts one year | `data/DATA.md` §"Parsed (2026-10-02)" (FIR vs PDF bullet). The City's two anchors fit only as assessment years (report − 2), which agrees with A1 if the City labels by assessment year: `tests/test_build_share_series.py::test_reproduces_upe01548`, `docs/DECISIONS.md` 2026-10-19 |
| A2 | Equalized assessment has one basis from the 2000 report on. The 1998–1999 reports (taxation 1997–1998) are printed "capped" and are NOT on it: the boundary raised both cores against their rings (measured 2026-11-20) | SUPPORTED (2000–2026; no stated method change, the 2011 step is the 2008–2010 gap, railway moved into linear in 2020); the capped years are kept but marked in `basis_note`, and the headline starts at taxation 1999 (DECISIONS 2026-11-25) | A 1997 start understates the core's fall by about 0.3–0.9 pp on `nr`, 1.3–2.6 pp on `nr_linear` / `nr_all` | `docs/FINDINGS_equalization_basis_2026-11-20.md`; `tests/test_build_share_series.py::test_capped_reports_understate_the_core` pins the uneven boundary, `test_capped_years_say_so_in_basis_note` the marking; the pre-2000 cap rule is unsourced |
| A3 | The PDFs are the original equalized assessment; FIR `EA` is a later, revised extract | SUPPORTED (2025 only) | A4's estimate fails with it | `data/DATA.md` §"Parsed (2026-10-02)"; test: `/home/opc/research/alberta-regional-viz/fir_pdf_gap_2026-10-17/join.py` on the next updated year |
| A4 | FIR is close enough to fill report years 2008–2010 | ACCEPTED (Peter, 2026-10-17; built 2026-10-19) | About 0.1–0.3 pp; up to about 1 pp in a downturn year | `docs/SPEC_phase1.md` §"Phase 1c"; seam guard `tests/test_build_share_series.py::test_fir_fill_is_within_the_accepted_seam_gap`; still open: text-layer 2008–2010 reports (`docs/DATA_ISSUES.md`) |
| A5 | Railway inside NR in 1998–2004 moves the share by ≤0.1 pp | UNVERIFIED for those years | The `nr` headline steps at 2005 | `docs/DECISIONS.md` 2026-09-28 railway row; test: FIR line 08290 for 1998–2004 |
| A6 | FIR 2001's NR column includes railway | SUPPORTED | 2001 FIR-vs-PDF comparisons are off by the railway amount | `data/DATA.md` §"Parsed (2026-10-02)" |
| A7 | Spruce Grove's negative 2015 conditional transfers are a reversal | UNVERIFIED | The `basis_note` text only | `data/DATA.md` §"Transfers per capita"; test: Spruce Grove's 2015 audited statements |
| A8 | Edmonton FCSS before 2007 is on a different basis | SUPPORTED | Six real years dropped | `docs/FINDINGS_spending_jumps_2026-10-10.md`; test: the City's 2005–2007 annual reports |
| A9 | Calgary's 2025 FCSS/housing move is another reclassification | UNVERIFIED (2025) | None while the series is unbuilt | `docs/FINDINGS_spending_jumps_2026-10-10.md`; `docs/DECISIONS.md` 2026-10-10 row |
| A10 | Nominal dollars are acceptable for core-vs-ring comparisons within a year | ACCEPTED (Peter, 2026-10-02); a deflator for growth across years is built (2026-12-04) | Growth across years is overstated if a chart skips the deflator | `docs/SPEC_phase1.md` (Dollars); `data/DATA.md` §"StatCan — CPI" |
| A11 | The brief's history and fiscal figures | UNVERIFIED (one already found wrong) | Phase 3 captions | `TODO.md` "Phase 3 gate" |
| A13 | FIR Schedule MR's municipal rates are what each member levied. Non-res is checked against the Regional Dashboard every year, but the dashboard repeats MR's Chestermere 2018 and 2020, Morinville 2021 and Stony Plain 2023 errors, so agreement does not prove a rate right; residential has no standing second source except Edmonton's (`pwis-wc4c`, 2014 on). FIR Schedule K(1) levies (one-off check 2026-11-28, 2009–2024, both regions) agree with MR's residential rates except the replaced years and 13 explained member-years (now a guard); K(1) cannot check NR rates (`data/DATA.md` §"Tax rates"), which a one-year spike check guards instead | SUPPORTED (non-res by the dashboard, which can echo MR; residential Edmonton only; all members by a one-off K(1) check, not a guard); Foothills 2024, Chestermere 2018 / 2020, Morinville 2021 and Stony Plain 2023 replaced | A wrong member-year moves its side's pooled rate by that member's weight share; the replaced years are sized in `docs/DATA_ISSUES.md` | `tests/test_parse_fir.py::test_fir_nr_rate_matches_the_regional_dashboard`; `tests/test_build_tax_rates.py::test_no_member_rate_spikes_for_one_year`; `docs/DATA_ISSUES.md` 2026-11-26, 2026-11-28, 2026-12-01 |
| A14 | The core's share of the NR base continues on its linear 2015–2024 / 2020–2024 trend to 2035, with member rates held at 2026 and the ring's mix frozen (the Phase 2c scenario) | UNVERIFIED (a scenario premise, by design) | The scenario's 2035 rate moves by (core − ring rate) per point of share; the two windows bracket it | `docs/SPEC_phase1.md` §"Phase 2c scenario"; `tests/test_project_tax_rates.py` |
| A15 | Edmonton's core NR rate applies to its whole NR base, though parcels annexed from Leduc County in 2019 pay the lower of Edmonton's or Leduc County's rate for 50 years unless development conditions are met | ACCEPTED (immaterial) | At most ~0.05 mills (2019) to ~0.08 mills (2026) on Edmonton's core rate: Leduc County's NR base shows no drop at the annexation, which bounds the annexed NR base near 0.2B of Edmonton's ~43B | `docs/SPEC_phase1.md` §"Phase 2c"; City reports FCS00021rev (2021) and FCS00406 (2022), eSCRIBE 78486 and 130904 (text in the private `civic-docs-index-data` repo); OIC 359/2018 itself (eSCRIBE 9739) has OCR text since 2026-11-28, not confirmed against the PDF and not relied on |
| A12 | A fall in the core's `nr` share reflects non-residential base locating in the ring, not revaluation of existing property | UNVERIFIED (the share cannot separate them) | Most of the 2015–2025 fall, which is most of the 28-year fall in both regions | `docs/FINDINGS_headline_share_2026-11-13.md` §L0; test: a quantity series (new construction vs revaluation) for core and ring |
| A16 | Equalized assessment for taxation year T is valued at July 1 of T−1, so its CPI year is T−1 | ACCEPTED (Peter, 2026-12-04) | Every deflated assessment level shifts by one year's inflation | `data/DATA.md` §"StatCan — CPI"; A1 (the year semantics it rests on) |
