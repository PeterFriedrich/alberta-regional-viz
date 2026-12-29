# AUDIT LEDGER — what has been audited, when, and what came back

One row per **executed audit run**. This is the coverage map the audit docs
don't give individually: briefs are reusable *instruments*, findings docs record
*one run's output*, and the `project-audit` skill deliberately picks ONE target
per session — so nothing else says what has and hasn't been looked at. This does.

Rules: add a row when an audit **executes** (not when a brief is written); every
row carries a **pointer to the findings doc**; verdicts are **point-in-time** — a
row says the target was audited *as of that date*, not that it's still clean
after later changes. Not part of any session's mandatory reading — open it to
scope an audit or to check what has already been covered. Audits are framed
top-down, fundamental decisions first.

## Executed audits

| Date | Target / scope | Instrument | Output | Verdict (one line) | Outstanding |
|------|----------------|------------|--------|--------------------|-------------|
| 2026-12-29 | #5: are the 13 EMRB / 8 CMRB lists, FIR codes and "Calgary (Part II)" in `data/regions.csv` right? | Lists against the province's and the EMRB's own pages; codes against FIR's names; the 1995 annexation order | `docs/FINDINGS_member_lists_2026-12-29.md`; sources in `/home/opc/research/alberta-regional-viz/member_lists_2026-12-29/` | PASS: both lists and every code match; no test pinned the lists, one added. Part II is probably annexed land assessed on Rocky View's basis (inference), so summing it stands | The two regulations' own text, not read (automated requests refused) |
| 2026-12-23 | A12: does the City's real-growth estimate (FCS02483, 2010–2022) show the core share fell through new construction? Edmonton only | Criteria committed first, then one common market shift sized to the City's totals, a quantity-only share, FIR Schedule ST permits 2018–2022 | `docs/FINDINGS_real_growth_2026-12-23.md`; scripts in `/home/opc/research/alberta-regional-viz/real_growth_2026-12-23/` | UNVERIFIED, unchanged: the City's slides show it applied Edmonton's yearly market shift to the ring (correlation 0.98 over 13 years), so the estimate assumes the answer; permits put 47–72% of 2018–2022 construction in Edmonton against the City's 35%. FCS02218 Attachment 1 shows Edmonton's existing property lost value over 2014–2023, so revaluation is part of the fall; the ring's half has no source | The ring's assessment change split into growth and market value, not yet requested |
| 2026-11-20 | #2 / A2: is equalized assessment on one basis across reports 1998–2026? The pre-2000 "capped" totals, other method changes | `docs/AUDIT_equalization_basis.md`: report prefaces 1998–2026, two Municipal Affairs *Advisory Aspects* bulletins (1998, 1999), member growth across the capped/uncapped boundary, FIR EA 1997–2002, province-wide step scan, headline fall from 1997 vs 1999 | `docs/FINDINGS_equalization_basis_2026-11-20.md`; scripts and sources in `/home/opc/research/alberta-regional-viz/equalization_basis_2026-11-20/` | FAIL for the 1998–1999 reports: the uncapped 2000 report raised each core against its ring (NR: Edmonton +19.7% vs +9.0%, Calgary +44.0% vs +15.9%); a 1997 start understates the fall by 0.3–0.9 pp (`nr`), 1.3–2.6 pp (`nr_linear`, `nr_all`). SUPPORTED from 2000: no other method change; railway moved into linear in 2020 | Peter's call on the remedy (A: start at taxation 1999, recommended); the pre-2000 cap rule unsourced (Gazette, MA Guide not reached); FIR 2000 4–6% below the PDF for both cores, unexplained |
| 2026-11-13 | #1: does the fall in the core `nr` share measure base moving to the ring? Both regions, taxation 1997–2025 | `docs/AUDIT_headline_share.md`: criteria fixed first, then an exact per-member split of the share change, hold-one-side tests (nominal and constant-dollar), FIR Schedule ST permit values as a quantity proxy, former board members added back | `docs/FINDINGS_headline_share_2026-11-13.md`; scripts in `/home/opc/research/alberta-regional-viz/headline_share_2026-11-13/` | L0 CONDITIONAL: the Heartland is not the story on `nr` (3 members = 20.5% of Edmonton's fall; it is on `nr_all`), but 61% (Edmonton) and 81% (Calgary) of the fall came 2015–2025 while each core's NR assessment fell in nominal dollars, and permits don't account for it. L1 SOUND, L2 CONDITIONAL (no source splits NR), L3 CONDITIONAL (Rocky View 75%), L4 SOUND (≤0.17 pp on the fall) | Peter's call on the remedy (caveat wording, core-and-ring levels chart, per-member chart); a quantity series to settle L0; the CMA variant of decision 8 was never built; Rocky View 2023–2025 and Edmonton's 2021–2022 core drop unsourced |
| 2026-10-17 | Cause of the FIR-vs-PDF EA gap, every member, report years 1998–2025 | Three-way join: FIR `EA`, parsed PDFs and the province's "Updated equalized assessment" xlsx (2024–2026, retrieved 2026-10-17); core share rebuilt from FIR | `data/DATA.md` §"Parsed (2026-10-02)"; sources in `/home/opc/research/alberta-regional-viz/fir_pdf_gap_2026-10-17/` | EXPLAINED: FIR is a later, revised vintage (2025: updated report = FIR on 101/104, PDF = FIR on 81/104); gaps sit in the market classes; core share within 0.28 pp from 2005 except Edmonton 2016 (−0.84 pp `nr`) and 2024 (+0.70 pp `nr_all`) | Peter's call on filling 2008–2010 from FIR (TODO options a/b/c) |
| 2026-10-10 | Spending-series jumps seen in `notebooks/01_first_look`: Calgary-core FCSS 2022–25 and housing 2016/2022, Edmonton-core housing 2021–23 and FCSS 2005–07 | Every Schedule C line of the city that year (offsetting moves), and the cities' audited annual reports (totals tie to FIR 01580) | `docs/FINDINGS_spending_jumps_2026-10-10.md`; sources in `/home/opc/research/alberta-regional-viz/spending_jumps_2026-10-10/` | Calgary FCSS/housing: FIR classification (2016, 2020, 2022, probably 2025), not spending; Edmonton housing: real (AHIP, RHI, $70.0M non-cash Homeward transfer in 2022); Edmonton FCSS 2007: likely classification | Peter's call on the charting remedy (A/B/C); ring members, police and transit not checked; Calgary FCSS + housing +15%/−13% in 2023/2024 unexplained |
| 2026-10-03 | Q1: per-capita numerators (FIR, each year's boundaries) vs denominators (17-10-0155, 2021 boundaries), every member, 2001–2025 | 92F0009X change lists 2001–2025 (29 annexations that moved people), reconciled to census adjusted counts in all four windows and to 17-10-0142 vs 0155 in 2011 | `docs/FINDINGS_per_capita_boundaries_2026-10-03.md`; sources in `/home/opc/research/alberta-regional-viz/q1_boundary_audit_2026-10-03/` | FAIL vs the brief's bar: 58/525 member-years beyond 1% (Chestermere −8.2%, Rocky View +7.0%, Leduc County +5.1% for 18 years); Calgary police ring −2.6% (2001) via annexations out of the police-excluded counties; Calgary ring +0.75%; Edmonton core/ring ≤0.21% PASS | Peter's call on the remedy (A: as-of-year population from the event table, recommended; B: drop/caveat); 1997–2000 inherits the choice |
| 2026-10-02 | Decision 8 membership completeness: every municipality that stops appearing in the equalized reports, 1998–2026 | Vanished-name scan of `equalized_long.csv`, each one checked against StatCan SGC concordances 1996–2021 and 92F0009X | `data/DATA.md` §"CSD crosswalk"; `tests/test_build_share_series.py::test_every_vanished_municipality_is_classified` | FAIL → fixed: four villages that dissolved into members (Blackie, Entwistle, New Sarepta, Wabamun) were never summed in; Edmonton `nr` −0.22 pp (1998) to −0.01 pp (2021) | Phase 2 FIR transfers need the same four villages |
| 2026-10-02 | PDF equalized series vs FIR `EA` schedule, every member, report years 1997–2025 | `src/parse_fir.py` output joined to `member_assessment.csv`; row-sum check on both sources | `data/DATA.md` §"Parsed (2026-10-02)"; `tests/test_parse_fir.py` | WARN: 68% exact, 89% within 1%; FIR supports all four kept-as-printed anomalies as PDF errors; FIR's own Calgary 2001 NR is wrong; FIR systematically lower where they differ | Apply the four corrections (proposal); explain the systematic gap |
| 2026-09-28 | #4 parsed values: external + continuity | 1999 p11 / 2000 p10 by-type tables; spike-and-revert scan of `member_assessment.csv` | `docs/FINDINGS_quick_audits_2026-09-28.md` §#4 | WARN: parser faithful (2 reports tie to the dollar); 4 publisher-printed one-year anomalies, Airdrie NR=0 (2016) −1.9 pp Calgary, Sturgeon NR (2000) −2.4 pp Edmonton; "capped" pre-2000 method change found | Anomalies → verify vs FIR (DECISIONS 2026-09-28); continuity check built 2026-09-29; capping → #2 |
| 2026-09-28 | #6 known-defect confinement | Code read + mutation of the `is_sub` guard | `docs/FINDINGS_quick_audits_2026-09-28.md` §#6 | PASS; `is_sub` guard was untested (mutant green), test added | — |
| 2026-09-28 | #3 `test_reproduces_upe01548` strength | Alternative bases/years/zeroed members against the ±1 pp band | `docs/FINDINGS_quick_audits_2026-09-28.md` §#3 | WARN: pins basis (≥3.7 pp margin), not year convention (2021–2024 all pass) nor a zeroed small member | Second external anchor at another year |
| 2026-09-28 | #7 `CLAUDE.md` currency | Every claim and path checked against DECISIONS/SPEC/tree | `docs/FINDINGS_quick_audits_2026-09-28.md` §#7 | FAIL → fixed: "no output form decided" contradicted decision 3; SPEC missing from Key Files; `.venv` note added | Trimming Track A rules is Peter's scope call |

## Queued — briefed, not yet run

**Queued 2026-11-13 (S14), run in this order, one per session:**
1. *(Run 2026-11-13, see Executed. The brief stays as the instrument.)* **#1 headline share**: does the core NR share's fall measure base moving to the ring, or Heartland industrial growth? Brief: `docs/AUDIT_headline_share.md`.
2. *(Run 2026-11-20, see Executed.)* **#2 / A2 equalization basis**: the pre-2000 "capped" totals and any other method change inside 1997–2025. Brief: `docs/AUDIT_equalization_basis.md`.

*(Run 2026-10-03, see Executed. The brief stays as the instrument.)* **Q1 (queued 2026-10-03, S8): do per-capita numerators and denominators cover the same people?**
Every Phase 2/2b per-capita value divides FIR dollars by StatCan population.
- **The mismatch:** FIR dollars are reported on each year's own boundaries, but
  17-10-0155 back-casts every year to 2021 boundaries. Before an annexation, the
  absorbing member's population already counts the annexed residents while its
  spending doesn't serve them, and the losing member's runs the other way.
  Core/ring totals are hit only by annexations *between* core and ring
  (Edmonton or Calgary absorbing ring land). Ring-to-ring moves cancel in the
  ring total but bias member rows.
- **Measured so far:** one annexation. Leduc County → Edmonton (2019) moved 542
  people (`docs/SPEC_phase1.md` §"Population basis").
- **Instrument:**
  1. List every annexation 2001–2025 that involves a member, from Municipal
     Affairs orders in council and StatCan SGC change notes (92F0009X), with
     their dates.
  2. Size each in people: compare 17-10-0142 (2016 boundaries) with 17-10-0155
     (2021 boundaries) for the same years, and the census counts printed on
     both the old and new boundaries (each census prints the previous count
     adjusted).
  3. Rank by effect on the core and ring per-capita series (memory
     `audit-categories-by-members-not-names`: rank by numerator). Candidates to
     check first: Calgary ← Rocky View (2007), Edmonton ← Leduc County (2019),
     Beaumont ← Leduc County (2019), Airdrie ← Rocky View (2012).
- **Verdict scale:** PASS if no member-year moves more than 1% and core/ring
  less than 0.5%. Otherwise WARN or FAIL with the remedy sized, either a
  boundary note on the chart or an as-of-year population.
- **Why now:** it is a fundamental decision under every Phase 2 output (memory
  `audit-decisions-top-down`), and it has never been measured beyond one case.

## Never audited (candidates, roughly ranked)

Listed 2026-09-28, after Phase 1b, ranked top-down: the metric first, then the
data under it, then the project's shape. Each entry is a question, not a finding.

**A. The metric**

1. *(Run 2026-11-13, see Executed.)* **Does the headline measure what the argument claims?** The core share of the
   region's NR (fixed 2025 membership) falls 76% → 61%.
   - Question: is that "base moving to the ring", or industrial growth in
     Strathcona and Sturgeon (Industrial Heartland) that was never going to be
     Edmonton's?
   - Evidence: a per-member decomposition of the change, from
     `member_assessment.csv`.
   - Also: Calgary's decline since 2016 is still uninvestigated.
2. *(Run 2026-11-20, see Executed.)* **Is the series comparable end to end?** It joins two report layouts, a
   3-year gap and 28 years of equalization practice.
   - Did the method for equalizing linear, M&E or regulated property change
     inside 1997–2025? The NR+linear rise across the gap is explained as a
     composition effect; check that no rule change is also in it.
   - Evidence: the report prefaces (the 1998, 2002 and 2003 intros describe
     the method) and the MA Guide.
   - **Found 2026-09-28:** the 2000 report marks the 1997–1999 totals "capped" and
     2000 "uncapped" (+18.25%). Nothing in the repo covers it; start here.
3. *(Run 2026-09-28, see Executed.)* **How much does `test_reproduces_upe01548` actually pin?**
   - It is the only external anchor, and the City's basis is decoded "by fit",
     not stated.
   - Its tolerance is ±1 pp, against a year-to-year movement of about 1 pp.
     Size the tolerance against that distribution.
   - Can the City's basis be confirmed at the source instead of fitted?

**B. The data under it**

4. *(Run 2026-09-28, see Executed.)* **The 1998–2007 values have only internal checks** (row sums, subtotals,
   alignment). Two external checks are available:
   - The 1999 report's p12 prints Total Equalized for 1990–1999. Compare it
     with the parsed 1998/1999 grand totals.
   - A per-member year-over-year continuity scan (flag any jump over X%) would
     catch a column swap that still sums correctly.
5. *(Run 2026-12-29, see Executed.)* **Membership and aliases** (`data/regions.csv`, hand-maintained).
   - Check the 13 EMRB / 8 CMRB lists against a primary source.
   - Decision 8 says dissolved municipalities are merged into their absorber,
     but nothing has checked whether any dissolution into a member happened
     in 1997–2025.
   - Confirm what "City of Calgary (Part II)" (1998) actually is.
6. *(Run 2026-09-28, see Executed.)* **The known-defect tables now hold 15 corrections** (13 subtotal cells in `KNOWN_DEFECTS`, 2 row totals in `KNOWN_TOTAL_DEFECTS`). Each correction is justified by a
   sum. Is "corrected by name" still the right tool at that size, and is every
   correction confined to cells that are never output?

**C. The project's shape**

7. *(Run 2026-09-28, see Executed.)* **`CLAUDE.md` is stale, and it is read every session.**
   - It says "no output form is decided" and "write the spec before any
     pipeline code".
   - It still carries the Track A rules (St. Albert per-parcel, EPSG:3400) and
     points at the spike doc, but decision 1 dropped Track A.
   - Question: what should an always-loaded file hold now that Phase 1 exists?
8. **Should `docs/SCOPE_candidates.md` (281 lines) be split?** It mixes
   dropped-track notes, research distillations and the decision list. The
   decisions are locked and indexed in `DECISIONS.md`. Split it into live
   reference vs history?
9. **The parser's regression guard lives outside the repo.** Phase 1b's
   "2009–2026 byte-identical" check was an ad hoc scratchpad comparison, and
   the PDFs are gitignored, so CI can't parse them.
   - Candidate: commit a per-report fingerprint (row count plus a hash per
     report year) of `equalized_long.csv` and test against it.
10. **Is `parse_equalized.py` still the right shape?**
    - It is 500 lines. `parse_pages` holds two layout families and about ten
        year-specific rules added this session.
    - Question: split layout detection and rules from placement and
      reconciliation, or keep it one flow?
    - Measure it against the next foreseeable change: OCR of the 2008–2010
      reports.
11. **The data contract.**
    - `equalized_long.csv` now has 11 class values across two families, but
      only the spec and code say which is which.
    - Only `core_ring_share.csv` is committed.
    - Question: document the contract in one place (`DATA.md`, or a schema
      test)? `docs/ARCHITECTURE.md`, which is due before Phase 2, may be where.
12. **Is the governance tooling earning its keep here?** The template brought
    guards, hooks, the handoff machinery, `todo_archive` and
    `retrieval_report`. Have any of them fired or caught something in this
    repo, or are some dead weight? Count firings, not lines.
13. **Unsent upstream reports.** Five `DATA_ISSUES.md` rows are NOT SENT or
    WONTFIX, none sent. This is the standing failure mode, and it's not an
    audit so much as a check that the send happened.
