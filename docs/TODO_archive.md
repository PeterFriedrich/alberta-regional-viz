# TODO — archive of CLOSED items

Closed work moved out of `TODO.md` so the file that is read at the start of **every** session carries only live work. **Nothing here is a to-do.**

`TODO.md`'s `## Done` section keeps a one-line entry for each of these, so the *never redo a closed item without asking* rule still works by grepping there; this file holds the reasoning behind each one.

Items are verbatim as they were closed, newest-moved first in the order they appeared in `TODO.md`. Line numbers and "next up" markers inside them are historical — do not act on them.

---

- [x] **T-20. Phase 4 build: the v1 map app** — DONE 2026-12-25 (`docs/SPEC_phase1.md` §"Phase 4 build",
  decided 2026-12-22). One PR per step, guards first:
  1. `src/build_web_data.py` and `web/data/`: built 2026-12-23, with the Calgary CMA note's figures.
  2. The page, with d3 vendored: built 2026-12-23.
  3. The GitHub Pages deploy: built and first published 2026-12-23 (Peter's go-ahead), started by
     hand: https://peterfriedrich.github.io/alberta-regional-viz/. Since 2026-12-25 (Peter) a push to
     `master` that touches the page publishes it.

- [x] **T-19. Phase 3 build: boundaries and events** (`docs/SPEC_phase1.md` §"Phase 3",
  decided 2026-12-06). Guards first, then `src/fetch_boundaries.py`, `src/build_boundaries.py`
  and `data/events.csv`. Before committing any city geometry, read and quote the two cities'
  terms of use (both portals render them in JavaScript; not readable from the box). Explain
  the 782.1 vs 773.15 km² Edmonton gap. Amend the two 2026-12-06 Phase 3 DECISIONS rows to
  cite the guards.
  2026-12-08: parts 1–2 done (fetch; `src/build_boundaries.py`, its guards and committed
  output; the boundaries row cites them; terms quoted, gap explained in `data/DATA.md`).
  Left: `data/events.csv` and its guards (the events row still `[unverifiable]`); read
  O.C. 364/2021 and 210/2023 (A22).
  2026-12-10: `data/events.csv` (16 rows) and `tests/test_events.py`; the events row cites
  them. Left: O.C. 364/2021 and 210/2023 (A22).
  DONE 2026-12-22: everything built. O.C. 364/2021 and 210/2023 stay unread; `docs/ASSUMPTIONS.md` A22 holds them, pinned by an adjacency test.

- [x] **T-2. Phase 3 gate: verify the brief's history from primary sources before any
  of it reaches an output.** The research reports cite by
  name, with no URLs. Checked 2026-09-26 against Wikipedia only: 1979 LAB bid,
  331.1 → 700.6 km², Nisku retained. Found wrong: the Leduc annexation is
  2019 / 8,260 ha, not 2017 / ~9,500 ha. 72→60% is now sourced (UPE01548, 13 EMRB
  members). **Checked 2026-12-05 against the primary documents**
  (`research/alberta-regional-viz/t2_history_2026-12-05/notes.md`): LAB Order
  14000 (signed 1980-11-14) annexed all of St. Albert and Strathcona west of
  Hwy 21, including Sherwood Park and Refinery Row. The reports say it excluded them
  (✘). Its hearing ran 105 days, not 106 (✘). O.C. 538/81 (1981-06-11, s.20.2 MGA,
  effective 1982-01-01) left them out. The 10-year reimbursement is confirmed:
  *Public Accounts 1982-83* Vol. 2 p. 26.12 (O.C. 680/82, $4.72M) pays "1982 Edmonton
  annexation transition grants" to Sturgeon, Strathcona and Parkland, after "the
  decision to compress the payment from ten years to five years". **O.C. 1230/81**
  (1981-12-16) amends 538/81. It replaces Schedule B, the boundary description, which differs at
  survey level NE of St. Albert along Hwy 2 and at Hwy 16 near Plan 4005 PX. It also replaces Clause
  III: annexed farm buildings are assessed as rural farm buildings for 1982-86. The 1982 boundary is
  538/81 as amended by 1230/81. **O.C. 700/81** (1981-07-29) disapproves LAB Order 9241
  (1977), which the Municipal Affairs index lists as effective 1978-01-01. Don't build the
  1978 boundary from index rows. **Fiscal figures checked 2026-12-05 (S31)**
  (`research/alberta-regional-viz/t2_fiscal_2026-12-05/notes.md`): CSKA $397/capita ◐ (an
  average of **gross** spending 2010–2020, PDF p. 79; net is $316, so not "fully
  self-funded"); police share ✔ (GoA release 2025-12-18: up to 30% under the 2020 model,
  effectively 19% on 2018 costs, 22% from 2026-27; AR 7/2020 as amended by 301/2025: 22/24/26/28/30%
  through 2030-31); LGFF ✔ (2024 $724.2M paid = $722M + a one-time $2.2M top-up; 2026 $800M,
  2027 $895.3M; the 2026 Calgary+Edmonton split is $423M on the program page and $427M in the
  fact sheet); Calgary EC2026-0284 Attachment 2 ✔ ($1.05B 2016–2026, $145M for 2027; a second,
  different $145M on p. 4 is financing costs). **Remainder checked 2026-12-05 (S32)**
  (`research/alberta-regional-viz/t2_remainder_2026-12-05/notes.md`): police start share ✔ (AR 7/2020
  as first made: 10% 2020-21, 15%, 20%, then 30% from 2023-24; "rose to 30% in 2024" is a year late);
  "≈6%" ✔ as Coun. DJ Kelly's conversion (CBC 2026-06-04), not the report's (Mayor Farkas said 5–10%);
  Paquette ledger ✔ as the reports describe it ($718M = 539 + 95 + 38 + 28 + 18 on aaronpaquette.ca;
  of FCS02218 only the 32% non-resident VKT matches, Attachment 1 p. 113). Not found at day
  precision, so quote at the precision that is primary: the LAB filing as **March 1979** (brief dated
  1979-03-20; the 22nd is Wikipedia-only) and the RPC dissolution as **1995** (no Minister's order found).
  — DONE 2026-12-05

- [x] **T-18. Add a licence to the repo.** DONE 2026-12-05: `LICENSE` (MIT + carve-outs), `LICENSE-docs` (CC BY 4.0), README §"Licence", guarded by `tests/test_license.py`. The repo is public and has no `LICENSE`;
  `edmonton-tax-viz` has `LICENSE` (MIT, with carve-outs for the OGL data and vendored
  libraries) and `LICENSE-docs` (CC BY for prose), guarded by its `tests/test_license.py`.
  Decide the split here (code, prose, data derived from OGL-Alberta and StatCan) before
  Phase 4 ships a page; found while closing T-14.

- [x] **T-9. Caption the NR+linear rise across the 2007–2009 gap.** — DONE 2026-12-05 · caption in `notebooks/01_first_look.py` §1, wording in SPEC §"Chart text"; re-measured 2006 → 2010: +4.0 pp vs +1.0 on nr, 1.2 pp if linear had grown like market value. The 2007–2009 years have been FIR-filled since 2026-10-19, so there is no gap left, only the rise. Edmonton's `nr_linear`
  share is 67.2% for taxation year 2006 and 71.1% for 2010, while `nr` barely moves
  (75.3% → 76.2%). Market NR more than doubled in those years, while regulated linear
  grew about 25%, and linear is a larger share of the ring's base. It is a
  composition effect, not a data break, but a chart spanning the gap reads as a jump.
  This belongs to the Phase 4 chart text.

- [x] **T-16. Caption the region definition on every share chart.** — DONE 2026-12-05 · Calgary CMA caption in `notebooks/01_first_look.py` §1 (re-measured: 1.5–2.4 pp, fall 12.1 vs 12.9), wording in SPEC §"Chart text". Besides "2025 board membership
  applied to all years": Calgary's StatCan CMA, which leaves out Foothills County, Okotoks and
  High River, would put the core's `nr` share 1.5–2.4 pp higher in every year with about the same
  fall (`docs/FINDINGS_headline_share_2026-11-13.md` §"Follow-up 2026-12-04: the CMA variant").
  Phase 4 chart text, with T-9.

- [x] **T-14. Phase 4 architecture pass: propose "no runtime third-party dependency"** — DONE 2026-12-05 · DECISIONS row 2026-12-05; guard `tests/test_no_runtime_deps.py`; SPEC §"Phase 4 runtime".
  as a DECISIONS row — every file the browser needs is static in the repo (no
  third-party APIs or tile CDNs), guarded by a test that scans built pages for
  external URLs. Include the attribution line (OGL-Alberta, StatCan Open
  Licence, and OSM if any OSM-derived layer is used). From the retired claude.ai spec.

- [x] **T-13. Population 1997–2000.** — DONE 2026-12-05 · 17-10-0155 starts in 2001, so `per_capita_5yr` starts in 2005,
  although FIR transfers go back to 1994. Look for an older StatCan CSD
  estimate series. Otherwise, propose linking the 1996 census count to the 2001 estimate by
  each member's 2001 estimate-to-census ratio. Until then, per-capita series start in 2001.
  **Use each year's own boundaries** (decided 2026-10-03, audit Q1). The 2001 census adjusted six members'
  1996 counts for boundary changes (Beaumont, Leduc, Leduc County, Parkland, Foothills,
  Okotoks), so any back-extension inherits that choice.
  - **2026-12-04 (S25):** no StatCan CSD estimates exist before 2001. Peter approved **method C**:
    member share of its CD (census counts, geometric between 1996 and 2001) × the CD's July 1
    estimate (17-10-0039, spliced to 0152 at 2001). Back-test 2006–16 beats the census-link method
    (side level ±0.36% Edmonton, ±0.76% Calgary ring, vs −2.28%). Sources and scripts:
    `/home/opc/research/alberta-regional-viz/t13_population_1997_2000_2026-12-04/`.
  - **Open, Peter's call:** the original 1996 counts for the six members can't be fetched
    (www12 403, no Wayback). Options: (1) build with those six member rows on 2001 boundaries,
    flagged, plus an ASSUMPTIONS row that side totals are unaffected; (2) Peter saves the 1996
    census CSD page from a browser; (3) side rows only for 1997–2000.
  - **2026-12-05 (S27): built with option 1** (Peter). `src/backcast_population.py`; DECISIONS
    row 2026-12-05; ASSUMPTIONS A19 (side totals) and A20 (back-test transfers to 1996–2001).
    Chestermere and Rocky View flagged too (2001 map correction). `per_capita_5yr` now starts 2001.

- [x] **T-12. Inflation adjustment for the transfers timeline.** `transfers_per_capita.csv` is
  in nominal dollars (Peter, 2026-10-02). That doesn't matter for comparing core and ring in
  the same year, but a 25-year line overstates growth. Decide on a deflator (Alberta CPI?)
  at the chart stage. — DONE 2026-12-04: Alberta all-items CPI,
  2025 dollars, applied by the charts; outputs stay nominal. `src/fetch_cpi.py` →
  `data/processed/cpi_alberta.csv` (`docs/DECISIONS.md` 2026-12-04; ASSUMPTIONS A16 for the assessment year).

- [x] **T-5. CMA variant of decision 8: build it or amend the decision.** Never built, and nothing
  tracked it until audit #1. Adding former board members moves the fall by ≤0.17 pp
  (`docs/FINDINGS_headline_share_2026-11-13.md`). — DONE 2026-12-04: amended, the variant is
  dropped (`docs/DECISIONS.md` 2026-12-04). Calgary's CMA without Foothills, Okotoks and High River
  raises the core level 1.5–2.4 pp but moves the 1999→2025 `nr` fall only from −12.89 to −12.07 pp
  (FINDINGS §"Follow-up 2026-12-04: the CMA variant"). The caption is T-16.

- [x] **T-7. Schedule-blind `fir_long.csv` loaders.** `tests/test_parse_fir.py::load_fir`, the loader
  in `tests/test_build_share_series.py` (~line 279) and `src/build_transfers.py` (~line 50) key
  rows by line code without the schedule, and `load_fir` sums across schedules. Nothing collides
  today for the lines they read, but MR reuses 100xx across MR_RATE / MR_LEVY / MR_ASSESS. Key
  them on `schedule` (code review of the K(1) guard PR, 2026-11-29; pre-existing). DONE 2026-12-04: all three keyed on schedule; `test_load_fir_keeps_schedules_apart`, `test_transfers_read_schedule_d_only`.

- [x] **T-6. NR K(1) triage.** — DONE 2026-12-01: two MR errors fixed (Morinville 2021, Stony Plain 2023; DECISIONS 2026-12-01); K(1) is not usable as an NR guard (`data/DATA.md` §"Tax rates"), replaced by a one-year spike check. Original item: K(1) columns 03935 + 03960 ÷ EA 08275 + 08265 + 08290 − built NR
  rate is noisy (2026-11-28): Sturgeon in every year, High River 2009–2014, Devon 2019–2020,
  Cochrane and Chestermere 2022–2024, Morinville 2021, Stony Plain 2018–2020 and 2022. Triage each
  against bylaws as the residential hits were, then decide whether an NR guard is possible
  (`K1_TAX` is already parsed; from 2021 K(1) has a Small Business Tax column, 03965, not parsed).


- [x] **K(1) guard (plan first: parser change + an all-member test).** A one-off check
  (2026-11-28) of FIR Schedule K(1) levies against MR rate × base, 2009–2024, both
  regions, found Chestermere 2018 / 2020 (fixed, DECISIONS 2026-11-28). Make it a
  standing guard: parse K(1) into `fir_long.csv`, then test K(1) ÷ base − MR rate per
  member-year against a band (≈ education requisition through 2020, ≈ 0 from 2021, Edmonton from 2023;
  `data/DATA.md` §"FIR Schedule K(1)"). Residential hits triaged 2026-11-28 against
  the members' bylaws: MR is right in every one, and each is a K(1) artefact, so they
  become the test's logged exceptions (Chestermere 2009–2012, High River and Spruce
  Grove 2021–2022, Edmonton 2021–2022, Rocky View 2021–2023). Residential only; the NR
  version is noisier and untriaged (Sturgeon all years, High River 2009–2014, Devon
  2019–2020, Cochrane and Chestermere 2022–2024).
  CLOSED 2026-11-29: `K1_TAX` parsed; residential guard `tests/test_build_tax_rates.py::test_residential_rate_matches_fir_k1_levy_over_base` (band 0.55 mills, the 13 explained member-years as a set that must still fail; red with the Chestermere 2018 or Foothills 2024 residential fix removed). NR moved to its own item.


- [x] **Residential and NR sub-class rates left out of the pool.** MR prints one rate per
  class, but some members levy a second rate inside it: Spruce Grove's multi-family
  residential (9.36 mills in 2021, 9.23 in 2022, on ~4.5% of its residential base,
  against 6.67 / 6.59; Bylaws C-1158-21, C-1196-22) and Beaumont's small-business NR
  (MR line 10036, ~92% of its NR base in 2025–2026). Find whether MR's 10030 / 10034
  base includes them, then size the change to each side's pooled rate (expected
  ≤ 0.02 mills) before deciding anything.
  CLOSED 2026-11-29 (#66): Beaumont's 10036 is a misfiling, now pooled (DECISIONS 2026-11-29); Devon has no small-business class; Spruce Grove multi-family sized at ~0.01 mills on the ring, recorded in `data/DATA.md`, not fixed.


- [x] **Phase 2c tax rates: notebook section (PR 3).** `tax_rates.csv` is built
  (DECISIONS 2026-11-26). Chart core vs ring vs pooled `nr` and `residential` from 1999,
  both regions, with the `weight_basis` switch at 2025 marked; and the dollar gap on a
  $1M non-res property. Open: Foothills 2024 (FIR vs dashboard; needs its 2024 bylaw).
  A forward projection is a separate proposal.


- [x] **Owner runs:** `merge PR #51 (Recover #50: headline remedy charts)` — the headline share charts (capped years hollow, levels, per-member contribution) aren't on master until it lands; it changes notebooks, so no self-merge · confirm: `gh pr view 51 --json state -q .state` prints MERGED · medium · since 2026-11-26

- [x] **Headline share: Peter's call on the remedy** (audit #1, 2026-11-13, L0 CONDITIONAL;
  `docs/FINDINGS_headline_share_2026-11-13.md` §Recommendation). Most of the fall in the core
  `nr` share came 2015–2025, while each core's NR assessment fell in nominal dollars. Proposed:
  a caveat on every share chart (wording drafted), a companion chart of core and ring levels,
  and a per-member contribution chart. Follow-ups, none blocking:
  - a quantity series (new construction vs revaluation) to settle L0 (A12);
  - a City source for Edmonton's 2021–2022 core drop; Rocky View's 2023–2025 rise against the
    county's assessment reports;
  - **the CMA variant of decision 8 was never built** and nothing tracked it: build it, or
    amend the decision (adding former board members moves the fall by ≤0.17 pp).
  **Closed 2026-11-25: full set** (`docs/SPEC_phase1.md` §"Chart text for the core share",
  notebook 01 §1–1c). Follow-ups carried to the two items below.


- [x] **Capped 1997–1998: Peter's call on the remedy** (audit #2, 2026-11-20, FAIL for the
  1998–1999 reports; `docs/FINDINGS_equalization_basis_2026-11-20.md` §4). Those two points
  understate the core against the ring. Options: A (recommended) start the headline at taxation
  1999, keep 1997–1998 in the CSV with a "capped" `basis_note` and a marked break; B keep 1997
  with a caption; C drop them. A and C change `core_ring_share.csv`. Decide together with the
  headline-share remedy below, since both set the caption.
  **Closed 2026-11-25: option A** (DECISIONS 2026-11-25), rows marked in `basis_note`.


- [x] **Find a second external anchor at another year** for the share series. Done
  2026-10-19: UPE01548's 72% (2008) is in the FIR-filled years, and both anchors
  fit only as assessment years (`docs/DECISIONS.md` 2026-10-19).


- [x] **Fill report years 2008–2010 from FIR.** Built 2026-10-19
  (`docs/SPEC_phase1.md` §"Phase 1c").


- [x] **Explain the systematic FIR-vs-PDF gap before using FIR as a source.**
  Explained 2026-10-17: FIR's EA is a later, revised vintage of the PDF
  figures. See `data/DATA.md` §"Parsed (2026-10-02)".


- [x] **PETER'S CALL — what to do with the classification-unstable spending series.** — DECIDED A and BUILT 2026-10-10: `NOT_COMPARABLE`/`ONE_OFF` in `src/build_spending.py`, DECISIONS row.
  (`docs/FINDINGS_spending_jumps_2026-10-10.md` §"Options".) Calgary moves amounts between
  its FCSS, housing, economic development, planning and land & housing rentals lines in
  FIR: 2016, 2020, 2022 and probably 2025. Edmonton FCSS before 2007 is probably on another
  basis, and Edmonton housing 2022 includes a $70.0M non-cash transfer to Homeward Trust.
  A: drop Calgary-core FCSS and housing from charts (recommended); B: combine FCSS + housing
  from 2009 with gaps; C: keep and mark.


- [x] **Calgary FCSS swings year to year.** — CHECKED 2026-10-10: mostly FIR classification, see `docs/FINDINGS_spending_jumps_2026-10-10.md`. Schedule C 01400 is $233M (2022), $185M (2023),
  $136M (2024) and $245M (2025), as printed. Check against Calgary's annual reports before
  the FCSS chart ships: a reclassification would be a basis break, not spending.


- [x] **Unexplained jumps in the spending series** — CHECKED 2026-10-10: Calgary housing = classification; Edmonton housing = real (AHIP, RHI, $70.0M Homeward transfer); Edmonton FCSS 2007 = likely classification. `docs/FINDINGS_spending_jumps_2026-10-10.md`. (seen in `notebooks/01_first_look`,
  2026-10-10): Calgary-core housing dips in 2016 and 2022, Edmonton-core housing spikes
  2021–2023, Edmonton-core FCSS more than doubles over 2005–2007. Same check as the
  Calgary FCSS item before any of them is quoted.


- [x] **PETER'S CALL — per-capita population on each year's boundaries?** — DECIDED A and BUILT 2026-10-03: `population_asof`, `data/annexations.csv`, DECISIONS row. (audit Q1, 2026-10-03,
  `docs/FINDINGS_per_capita_boundaries_2026-10-03.md` §"Remedy, sized"). On 2021 boundaries:
  - 58 of 525 member-years are off by more than 1%. Worst: Chestermere −8.2%, Rocky View
    +7.0%, and Leduc County +5.1% for 2001–18.
  - Calgary's police ring is −2.6% in 2001 and −0.7% in 2011, because about 1,560 people
    annexed out of the police-excluded counties already sit in the ring's denominator.
  - Edmonton's core and ring are within 0.21%.

  Options:
  - **A (recommended):** commit the 29-row annexation table (StatCan 92F0009X) and derive
    `population_asof` for both builds. This changes the `population.csv` contract, so
    propose it first.
  - **B:** keep 2021 boundaries, drop the 58 member-years from member charts, and note
    the bias on charts.

  Don't build either without a yes. The choice also governs the 1997–2000 item below.

- [x] **Next session: run audit Q1** — DONE 2026-10-03 (S9). It FAILs the brief's bar:
  `docs/FINDINGS_per_capita_boundaries_2026-10-03.md`; the remedy is the next item.
  (`docs/AUDIT_LEDGER.md` §"Queued"): whether the per-capita
  numerators (FIR, each year's own boundaries) and denominators (StatCan, back-cast to 2021
  boundaries) cover the same people, across every annexation 2001–2025 involving a member.
  Queued 2026-10-03.


- [x] **Where do rural counties record Police Funding Model payments?** Parkland, Rocky View
  and Sturgeon report $0 police in every year 2017–2023, including after the model started
  in 2020, and no protective-services line shows a matching step. Ask Municipal Affairs, or
  check a county's audited statements. Also check the single-year zeros: Cochrane 2022,
  Devon 2021.
  **Done 2026-10-03 (S8):** the Police Funding Model is a provincial requisition on the tax
  bill, not a municipal expense (Parkland County). Cochrane 2022 booked police under bylaw;
  Devon 2021 booked all protective services as "other". Exclusions unchanged
  (`data/DATA.md` §"Spending per capita").


- [x] **Phase 2b module (proposal first: a new module).** Spec locked 2026-10-02
  (`docs/SPEC_phase1.md` §"Phase 2b basis"). Parse Schedule C (Operating ≤2008; accrual
  2009+), Schedule E amortization (2009+) and Schedule E sales and user charges for the
  four functions, absorbed villages included. Build gross and net-of-user-charges per
  capita for members and core/ring. Tests: an independent recompute, and no common step at 2009.
  **Done 2026-10-02 (S8):** `parse_fir` schedules C_OP/C/E_AMORT/E_UC, `src/build_spending.py`
  → `spending_per_capita.csv`. The 2009 step is measured on the cities' restated 2008
  (≤3% for police, transit and FCSS), and housing starts in 2009 (DECISIONS 2026-10-02).


- [x] **Phase 2 transfers: include the four absorbed villages' FIR rows** Done 2026-10-02: `absorbed_fir_codes` in `regions.csv`; `src/build_transfers.py`. (Blackie,
  Entwistle, New Sarepta, Wabamun) in their members' totals, as Phase 1 now does.
  `fir_long.csv` holds member codes only; look up the villages' FIR codes in
  `data/fir_schema.json`.


- [x] **Population module (proposal first: a new module).** Built 2026-10-02: `src/fetch_population.py`, `tests/test_population.py`. Fetch StatCan table 17-10-0155
  (decision 2026-10-02; `docs/SPEC_phase1.md` §"Population basis"), keep the 21 members
  through `data/csd_crosswalk.csv` (2021 rows), and write a per-member, per-year population
  file that records the release date. Its test should pin the table ID, the 2001 start, and
  one member per region against values checked by hand. That test replaces the decision row's
  `[unverifiable]`.


- [x] **Phase 1 omits four dissolved villages that decision 8 merges into members.**
  Fixed 2026-10-02: `+part` aliases in `regions.csv`, with `member_values` able to sum several
  parts per member per year. Guarded by `test_every_vanished_municipality_is_classified`.
  Edmonton `nr` −0.22 pp (1998) to −0.01 pp (2021).


- [x] **CSD crosswalk before Phase 2 population.** Built as
  `data/csd_crosswalk.csv` (one row per member per census year, plus rows for the
  four absorbed villages), pinned by `tests/test_csd_crosswalk.py`; sources in
  `data/DATA.md`.


- [x] **Apply FIR's values to the four kept-as-printed anomalies** DONE 2026-10-02: six cells in `data/corrections.csv` (DECISIONS row 2026-10-02). (the DECISIONS
  row of 2026-09-28 pre-decides "a flagged correction, with the printed value
  kept alongside"; FIR now supports all four). This changes
  `core_ring_share.csv`, so **propose the mechanism first**: where corrections
  live (a committed corrections table read by `build_share_series.py`?), how
  the printed value is kept, and how `KNOWN_ANOMALIES` /
  `test_suspect_printed_values_are_kept_until_verified` change in the same
  commit. Open question for Peter: replace only the flagged cell, or the whole
  row? Devon 1999 differs in NR, linear and M&E alike.


- [x] **Phase 2 — FIR parse** DONE 2026-10-02: `src/parse_fir.py` → `data/processed/fir_long.csv`; year mapping, full EA cross-check, the four anomalies and the transfers continuity are in `tests/test_parse_fir.py`; findings in `data/DATA.md` §"Parsed (2026-10-02)".
 (the fetch and the schema pin are done,
  2026-10-01: `src/fetch_fir.py`, `src/fingerprint_fir.py`,
  `data/fir_schema.json`). The next module, `src/parse_fir.py`, reads by
  `regions.csv` → `fir_code` and the row's own YEAR, not the folder name.
  **Then verify the four printed anomalies** (DECISIONS row of 2026-09-28):
  Airdrie NR 2016, Sturgeon NR 2000, Devon 1998 and Calgary linear 2002. The
  plan was to check against FIR *taxable* assessment, but `MR(2)` exists only
  from 2023. Use FIR's `EA` schedule instead: the same equalized metric, a
  second publication, covering 1997–2025. A disagreement is evidence of a print
  or parse slip. Agreement means the publisher printed the same number twice,
  which does not show it is right. **Extend the check from the four anomalies to
  every member-year, 1997–2025** (CW reply 2026-10-02): a full FIR-EA vs PDF
  diff is cheap once both are parsed, and it catches parse slips anywhere.
  Settle the year mapping first (does FIR financial year Y carry report year
  Y or Y+1?). A confirmed error gets a flagged correction,
  and the guard test is updated in the same commit. Then check year alignment
  (FIR financial year Y vs equalized taxation year) on non-anomalous years
  before trusting it.
  **Transfers** (decision as amended 2026-10-01): sum 01910+01920 through 2022
  and 01912+01922 from 2023, and add a test that no member's total steps at
  2022→2023 beyond its normal year-to-year variation. The DECISIONS row cites it
  as owed.


- [x] **Decision 9 needs re-deciding: FIR lines 1912/1922 exist only from 2023.**
  DECIDED 2026-10-01: total provincial transfers (DECISIONS row 2026-10-01).
  For 1994–2022 the provincial transfer lines are 01910 *Unconditional* / 01920
  *Conditional*, which is a different cut from operating/capital
  (`data/DATA.md` §"Fetched into this repo";
  `tests/test_fir_schema.py::test_provincial_transfer_codes_change_meaning_in_2023`).
  Options: the conditional/unconditional pair through 2022 with a 2023 break
  marker; total provincial transfers (01910+01920 → 01912+01922) as one series;
  or 2023+ only. Peter's call, and it comes before the transfer parse.


- [x] **Strip the SYNC TEST marker before or with the next real commit.** The last
  bullet of `docs/SCOPE.md` (the "SYNC TEST 2026-09-30" one, padded to about 8 KB
  so the claude.ai Project's file size visibly changes). Delete it, run
  `.venv/bin/python scripts/make_brief.py --write`, and commit `docs/BRIEF.md` with it.
  Then close this item.


- [x] **Proposed: a build-time continuity warning** in `build_share_series.py`. It
  would log any member whose basis value jumps and reverts, or drops to zero.
  `test_reproduces_upe01548` can't see a zeroed small member. The thresholds need
  sizing against the year-on-year distribution first. This is a new behaviour, so it
  needs Peter's OK before it is built.
  **Done 2026-09-29:** built as a failing check with `KNOWN_ANOMALIES` (`check_continuity`; DECISIONS 2026-09-29).


- [x] **Phase 1b — the 1998–2007 reports** — DONE 2026-09-28: the series now covers taxation
  years 1997–2006 and 2010–2025; railway sits inside the old NR (the `nr` basis is flagged);
  2009–2026 output is byte-identical. Spec §"Phase 1b (built 2026-09-28)". (Publication
  `1844032`, text layer.) This extends the series back to taxation year 1997. It is a different layout and class set
  (residential incl. farmland / NR / M&E / linear), so check whether NR includes
  railway there. Spec §"Out of scope".


- [x] **The reproduction test never runs on the merge gate.** — DONE 2026-09-27: `core_ring_share.csv` committed, skip removed. `data/processed/` is
  gitignored, so `test_reproduces_upe01548` skips in CI. Option: commit
  `core_ring_share.csv` (96 rows, derived from OGL-Alberta data) so CI checks it.
  This changes the output contract, so propose it before doing it.


- [x] **Phase 1 build (`docs/SPEC_phase1.md`).** Done 2026-09-27: fetch → parse →
  build for 2011–2026, 21 members found in every year, `test_reproduces_upe01548`
  passes (Edmonton NR+linear 59.6% for taxation year 2022, against the City's 60%).


- [x] **PETER'S CALL — scope.** (All 11 decided 2026-09-26; see `docs/DECISIONS.md`.) The eleven decisions in `docs/SCOPE_candidates.md`
  §"Decisions that are Peter's": 1–5 as of 2026-09-18 (which track leads;
  municipality set; output form; Edmonton's own numbers reused or recomputed;
  no shared code yet), plus 6–11 from the 2026-09-26 timeline brief (framing;
  Calgary; region definition; transfers basis; normalization; voting overlay).
  **6, 7 and 11 were decided 2026-09-26** (timeline is the main scope; Calgary as
  a split-screen snapshot; voting deferred). 8–10 went out for research: the prompt
  is `/home/opc/research/alberta-regional-viz/region_transfers_normalization_prompt.md`;
  **8–10 were decided 2026-09-26** as the reply recommended. Still open: 1–5,
  most of which 6–10 now answer (track: B's FIR/equalized data is the spine; municipality
  set = decision 8; output form = map + timeline + split screen). Confirm those,
  plus 4 (Edmonton recomputed from the provincial source, like every peer?) and 5.
  Gates everything below. Done when
  `docs/DECISIONS.md` carries a row per decision.


- [x] **Write `docs/SPEC_phase1.md`** (written 2026-09-26: the core-vs-ring assessment-share series.) once scope is decided (`CONTRIBUTING.md`:
  spec before code). Inputs/outputs, acceptance criteria, the comparability
  caveats that every output must carry (municipal-only vs total bill; raw vs
  equalized; lot-acre vs ground-acre).
