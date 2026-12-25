# SPEC — Phase 1: the core-vs-ring assessment-share series

Written 2026-09-26. Scope decisions 1–11 are locked (`docs/DECISIONS.md`). The
reasoning behind them is in `docs/SCOPE_candidates.md`. This spec covers Phase 1
only. The later phases are listed so Phase 1's outputs are shaped for them, but
they get their own specs.

## Where Phase 1 sits

| Phase | Builds | Why in this order |
|---|---|---|
| **1** | Region membership table plus a yearly core-vs-ring non-residential assessment share for Edmonton and Calgary, from the equalized assessment reports | This is the backbone metric of the timeline, and it is checkable against the City's own figure |
| 2 | FIR total provincial transfers and StatCan population, per capita | Decision 9, as amended 2026-10-01. Needs the FIR fetch copied from the Edmonton repo (decision 5) |
| 2b | FIR spending by function, per capita, core vs ring: Police, Public Transit, Family and Community Support + Public Housing Operations | The "what each side carries" half of the backbone. Same FIR fetch and population as Phase 2 |
| 3 | Member polygons for each year, 1997–2025 (core-vs-ring line exact each year, lines inside the ring as of 2025), Edmonton snapshots for 1980 and 1982, and a curated events table (§"Phase 3", decided 2026-12-06) | The map layer of the timeline. The history was verified first (T-2, done 2026-12-05) |
| 4 | The static map app: timeline with playhead, Edmonton ⇄ Calgary side by side | Decision 3, amended 2026-12-22. §"Phase 4 build" |

### The backbone (locked 2026-09-30)

One question: **how does the regional tax base split between core and ring over
time, and what does each side carry?** Phase 1 is the base, Phase 2 the money in
(transfers), Phase 2b the costs carried (spending by function), Phases 3–4 put
them on the timeline and map.

- **Phase 2b source.** FIR Schedules C (revenue) and E (expenses) break out, per
  municipality, the functions *Police*, *Other Protective Services*, *Public
  Transit*, *Family and Community Support* and *Public Housing Operations*
  (checked in the 2024 workbook only, 2026-09-30). The four built functions' codes
  carry the same line name in every year 1994–2025, on Schedules C/C Operating
  and E (`tests/test_build_spending.py::test_function_codes_carry_one_line_name_in_every_year`,
  2026-12-05). Net-of-own-revenue vs gross spending is
  a Phase 2b spec decision.
- **Shelter** has no FIR line. FCSS + public housing is the nearest proxy, and
  a chart must say so.
- **Parked** (not in Phases 1–4; revisit after Phase 2b ships):
  - the mandate register (fiscal-gap figures that exist only in PDFs, hand-curated);
  - homeless/shelter counts (Homeward Trust PiT is not OGL);
  - the Police Funding Model as a series (2020-21 → 2024-25 only; already ruled
    out as a transfer).
- **Research topic only:** the "lost tax base + lost votes → ring-vs-core
  coalition" idea. It came from the 2026-09-26 research brief, is unverified, and
  no output asserts it (`docs/SCOPE.md`). Annexation events on the timeline are
  factual annotations.

### Transfers basis (decided 2026-10-01)

Decision 9 named FIR lines 1912 (provincial operating) and 1922 (provincial
capital). The fetch showed those lines exist only from financial year 2023
(`data/DATA.md` §"Fetched into this repo"). From 1994 to 2022 the provincial
transfer lines are 01910 *Unconditional* and 01920 *Conditional*. That is a
different cut, not a renaming.

| $M (FIR D(1)) | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Edmonton, uncond./cond. → oper./capital | 0 / 386 | 0 / 453 | 87 / 431 | 106 / 411 | 92 / 457 |
| Edmonton, total | 386 | 453 | 518 | 517 | 549 |
| Calgary, uncond./cond. → oper./capital | 55 / 344 | 47 / 373 | 170 / 300 | 170 / 463 | 176 / 488 |
| Calgary, total | 399 | 420 | 469 | 633 | 664 |

- **Headline: the total.** It is 01910+01920 through 2022 and 01912+01922 from
  2023. It is the only basis that means the same thing in every year, and it
  shows no step at the reclassification in these two cores. A continuity test
  over every member lands with `parse_fir.py`.
- **Detail panel:** operating vs capital, 2023 onward only.
- **Unchanged from decision 9:** per capita, 5-year rolling averages,
  program-break markers at 2014, 2021–23 and 2024, and the separate
  "formula intent" panel for grantor allocations. **Added:** a 2023
  "FIR reclassification" marker.
- **Rejected:**
  - Plotting unconditional/conditional before 2023 next to operating/capital
    after it. Edmonton's unconditional line is 0 in every year checked
    (2019–2022), so the old split carries no information for the core.
  - Operating/capital from 2023 only. Three years is not a timeline.

### Population basis (decided 2026-10-02)

Decision 10 said "StatCan census counts, interpolated between census years".
The last census is 2021 (2026 results come out in 2027), so 2022–2025 would
have to be extrapolated, and the two ways of doing that both fail.

| | Edmonton | Calgary |
|---|---|---|
| Census count 2021 (98-10-0002) | 1,010,899 | 1,306,784 |
| July 1 estimate 2021 (17-10-0155) | 1,050,945 (+4.0%) | 1,356,293 (+3.8%) |
| Estimate growth, 2021→2025 | +17.8% | +18.9% |
| 2025 from extrapolating 2016–21 census growth | 1,077,794 (−13.0% vs estimate) | 1,363,477 (−15.5%) |

- **Extrapolation** misses the post-2021 boom and would overstate per-capita
  values by 13–16% in the newest years. The ring grew more slowly, so the
  error does not cancel between core and ring.
- **Census counts to 2021, then estimates** step up 3–5.5% in 2022 because
  the estimates correct for undercoverage. The step differs by member (2021:
  Fort Saskatchewan +5.5%, Parkland +2.9%, Edmonton +4.0%, Edmonton's ring
  +3.5%) and would read as a per-capita drop that did not happen.

**Decision:** population = StatCan July 1 estimates by CSD, table
**17-10-0155** (2021 boundaries), for 2001–2025, joined through
`data/csd_crosswalk.csv` (2021 rows). One source and one basis across the years
that have it.

- **Boundaries:** 17-10-0155 puts every year on 2021 boundaries. Wabamun is
  already inside Parkland, which matches decision 8's fixed membership.
  Annexations are back-cast, unlike the equalized assessment's as-of-year
  boundaries. The 2019 Leduc County → Edmonton annexation moved 542 people.
- **Per-capita denominators are on each year's boundaries (decided 2026-10-03).**
  FIR dollars cover each year's own boundaries. Audit Q1 found the 2021-boundary
  population off by more than its bar: 58 of 525 member-years beyond 1%
  (Chestermere −8.2%), and Calgary's police ring −2.6% in 2001
  (`docs/FINDINGS_per_capita_boundaries_2026-10-03.md`).
  - So `population_asof` = 17-10-0155 with each annexation's people moved back to
    the losing municipality for the years before it took effect, and forward
    for the years after 2021. Both builds divide by it.
  - The events are in `data/annexations.csv`: 29 from StatCan 92F0009X, with the
    effective date and the census count of the transferred area.
  - An annexation counts from the first year whose July 1 falls on or after its
    effective date.
  - The area's population is held at its pre-change census count in every
    earlier year.
  - Charts state "population: StatCan July 1 estimates, on each year's
    boundaries".
- **Revisions:** 2001–2020 are final intercensal estimates. 2021 is final
  postcensal, 2022–2024 updated postcensal, 2025 preliminary. The fetch
  records the release date, and later releases will move recent years.
- **1997–2000: modelled (decided 2026-12-05, T-13).** 17-10-0155 starts in
  2001 and no older StatCan CSD estimates exist. Each member's share of its
  census division, geometric between the 1996 and 2001 census counts, times the
  division's July 1 estimate (17-10-0039, spliced to 17-10-0152 at 2001):
  `src/backcast_population.py`. Six members are on 2001 boundaries in those
  years, and Chestermere and Rocky View carry the 2001 census's map correction
  differently from the estimates; their rows and every build row that uses them
  say so in `basis_note`. Rejected: linking the 1996 census count by each
  member's 2001 estimate-to-census ratio (back-test 2006–16: side level down to
  −2.28%, against ±0.76%). Details: `data/DATA.md` §"StatCan — population estimates".
- **Rejected:** extrapolation (−13% in 2025), and census counts followed by
  estimates (a 3–5.5% step in 2022). Census counts scaled by the 2021
  estimate-to-census ratio would avoid the step, but the result is a series
  StatCan does not publish, built to imitate one it does.

### Phase 2b basis (decided 2026-10-02)

Spending by function from FIR Schedule C, per capita (StatCan 17-10-0155),
core vs ring, 2001–2025. Functions (decision 2026-09-30): Police, Public
Transit, Family and Community Support (FCSS), and Public Housing Operations.
Expense codes 01210, 01310, 01400 and 01480 mean the same in every year with a
code row. 2001 is mapped by name.

**The 2009 accrual switch.** Before 2009, Schedule C comes as separate
Operating, Capital and Total files (cash expenditure). From 2009 there is one
accrual REVENUE/EXPENSE sheet: expense includes amortization and excludes
capital purchases. Schedule E reports amortization by function from 2009.

| $M | 2008 operating | 2009 expense − amortization |
|---|---|---|
| Edmonton police | 243.4 | 249.9 |
| Edmonton transit | 209.8 | 235.2 |
| Calgary police | 282.3 | 316.7 |
| Calgary transit | 279.8 | 295.7 |

- **Headline: gross operating cost per capita.** That is the Operating
  schedule's expenditure through 2008, and Schedule C expense minus Schedule E
  amortization from 2009. A 2009 marker goes on the chart. The step at 2009 is
  measured on restated 2008 figures, not tested statistically (next section).
- **Second series: net of user charges.** Gross minus Schedule E sales and user
  charges for the same function (fares, fees), which is consistent for
  1994–2025. It is the cost not paid by the service's users. Grants stay in,
  because they are in the Phase 2 transfers series.
- **Rejected: net of all function revenue.** From 2009, function revenue
  includes capital grants while expense carries only amortization, so the
  two do not match. Calgary's transit revenue goes from 137.6 (2008
  operating) to 225.9 (2009).
- **Police excludes the rural counties.** Parkland, Rocky View and Sturgeon
  report $0 police in every year checked (2017–2023), and Foothills does until
  2021. Rural areas get provincial RCMP service. The Police Funding Model
  payments these counties have made since 2020 are a provincial requisition,
  collected on the tax bill like the education tax, so they are not a municipal
  expense in any FIR function (Parkland County's property-tax page, checked
  2026-10-03). Police per capita therefore covers the cores and the ring
  members that report police spending, with those members' population, and the
  chart names who is excluded. Two single-year zeros are reclassifications and
  are excluded for that year: Cochrane 2022 booked police under bylaw
  enforcement, and Devon 2021 booked all protective services as "other".
- **Series not built: classification-unstable lines** (decided 2026-10-10,
  `docs/FINDINGS_spending_jumps_2026-10-10.md`). Calgary moves amounts between its
  FCSS, housing, economic development, planning and land & housing rentals lines from
  one FIR return to the next (2016, 2020, 2022, probably 2025), so its FCSS and housing
  series are not comparable year to year. Edmonton's FCSS line doubles in 2007 while the
  City's own "Community and family" spending grows 9%. `NOT_COMPARABLE` in
  `src/build_spending.py` builds no row for a unit containing Calgary (FCSS, housing,
  every year) or Edmonton (FCSS before 2007). The Calgary core-vs-ring comparison is
  therefore police and transit only; each ring keeps its FCSS and housing rows.
  Edmonton housing 2021–2023 is real (affordable-housing grants, the federal Rapid
  Housing Initiative), and its 2022 rows name a one-time non-cash transfer to Homeward
  Trust of about $70.0M in `basis_note` (`ONE_OFF`).
- **Caveats the charts carry:**
  - Public housing depends on how each city is organized. Calgary Housing
    Company is in Calgary's books ($102–128M in 2008–09). Edmonton's housing
    agency is largely separate ($19–34M).
  - FCSS is 80% provincially funded.
  - Shelter has no FIR line. FCSS + public housing is the nearest proxy
    (decision 2026-09-30).
- **Dollars:** nominal, as for transfers. Charts convert to 2025 dollars with
  `data/processed/cpi_alberta.csv` (Alberta CPI; DECISIONS 2026-12-04).

### The 2009 accrual switch, measured (2026-10-02)

Edmonton's and Calgary's 2009 annual reports restate 2008 on the accrual basis,
so 2008 exists on both bases. Where a statement line matches our 2009 gross
within 1% (the same scope), its restated 2008 against our 2008 cash Operating
figure is the size of the step. Figures in $K; sources and pages in
`/home/opc/research/alberta-regional-viz/accrual_switch_overlap_2026-10-02.md`.

| City, function | 2009 statement vs our gross | 2008 cash vs restated | Step |
|---|---|---|---|
| Edmonton police | 249,897 = 249,897 | 243,442 vs 237,495 | cash 2.5% above |
| Calgary police | 316,025 vs 316,684 | 282,318 vs 285,936 | cash 1.3% below |
| Calgary transit | 295,252 vs 295,633 | 279,795 vs 283,688 | cash 1.4% below |
| Calgary FCSS | 49,535 vs 49,669 | 50,856 vs 50,641 | cash 0.4% above |
| Edmonton public housing | 33,160 = 33,160 | 18,749 vs 27,100 | cash 31% below (accrual +45%) |
| Calgary social housing | 105,528 vs 123,627 | — | scope differs |

Edmonton's statement includes amortization in each function. Its 2008 figures
are net of the 2009 FIR amortization, as an estimate (2010's is within 0.5%).
Edmonton's transit and community lines are a different scope from the FIR
function and can't be used.

- **Police, transit and FCSS run through 2009.** The step is at most 3%, and
  its sign differs between the cities.
- **Public housing starts in 2009.** The restatement changed what the line
  covers, so there are no housing rows before 2009.
- **No statistical step test for police.** A year-on-year test was tried
  first. 2009 sits in the 2007–09 boom (median member police growth 16% in
  2008, 3% in 2010), so the transfers-style test fails police, FCSS and housing
  on real data. A trend-adjusted version still flags police (all-member total
  3.8% under trend against a 3.0% bar) and has no power for housing. It is kept
  as a backstop for transit (catches ±10%) and FCSS (±5%) only.

## Phase 1 goal

For every report year that has a text layer (2011–2026), produce each region's
core share of non-residential equalized assessment under **three class bases**.
Every number is traceable to a PDF page and row:

| Basis id | Classes in the numerator and denominator | Role |
|---|---|---|
| `nr` | Non-residential (non-regulated) | **Headline** (decision 10) |
| `nr_linear` | + NR linear + NR railway | Matches the City's UPE01548 series (spike) |
| `nr_all` | + co-generating M&E + M&E | Shown as the stacked layer (decision 10) |

Core = Edmonton / Calgary. Ring = the other members of the region's fixed set
(decision 8: 13 EMRB members / 8 CMRB members, applied to every year).

## Inputs

1. **The equalized assessment report PDFs**: the resource list comes from CKAN
   `package_show?id=2368-657x` on open.alberta.ca (OGL-Alberta), plus
   `1844032` for reports 1998–2008 (Phase 1b). The quirks are
   listed in `data/DATA.md` §"equalized assessment report (PDF series)".
2. **`data/regions.csv`**: hand-maintained and committed. It is the single
   source of region membership. Columns:
   - `muni_id`: a stable internal id that survives renames and status changes
   - `name`: current official name
   - `region`: `edmonton` | `calgary`
   - `role`: `core` | `ring`
   - `eq_aliases`: `|`-separated names as they appear in the reports (e.g.
     `Foothills No. 31, M.D. Of|FOOTHILLS COUNTY`)
   - `fir_code`: the province's 4-digit municipal code in the FIR workbooks
     (Phase 2; added 2026-10-01). FIR rows are matched on it, not on the name.
     Each member's code is constant across every FIR equalized-assessment
     schedule, 1997–2025.
   - `member_basis`: e.g. `EMRB 2025`
   - `notes`: status changes, with dates

   Dissolved municipalities merged into a member (decision 8) are `+NAME`
   part aliases on the absorbing member, summed into it while the report
   prints them separately: Blackie (Foothills), Entwistle and Wabamun
   (Parkland), New Sarepta (Leduc County). Their StatCan CSDs are the
   `absorbed` rows of `data/csd_crosswalk.csv`. A municipality that stops
   appearing in the reports fails `test_every_vanished_municipality_is_classified`
   until it is assigned to a member or listed as a non-member.

## Year semantics (resolved 2026-09-27)

The Municipal Affairs *Guide to Equalized Assessment in Alberta* §5 says the
2010 equalized assessment reflects the 2009 assessment roll: assessments
prepared in 2008 for taxation in 2009. So:

**`taxation_year = report_year − 1`**

Assessments are prepared in the year before that. Every output carries both
`report_year` and `taxation_year`. Charts are labelled by `taxation_year`,
which is the year a municipality's own reports (e.g. UPE01548) use.

## Parser approach (decided 2026-09-27)

**Read positioned words (`pdfplumber`), not text lines.** In the 2012–2016
layouts a zero is printed as a *blank cell*. Beaumont's 2014 row has 6
numbers for 8 columns, so a line-based parser cannot know which columns are
empty. Values are right-aligned, and each column's right edges agree to
within about 1 pt (measured on the 2014 report). The parser:

1. finds the header words on each page and derives an ordered column list
   with each column's right-edge x from the numbers beneath it;
2. assigns every numeric token on a municipality row to the column whose
   right edge it matches (within 3 pt). A token matching no column fails the
   page;
3. treats a column with no token on that row as 0, and records that it was
   blank rather than an explicit 0.

A row whose value lands in the wrong column **still sums to its total**, so
reconciliation alone cannot catch a placement error. The alignment check in
step 2 is the guard for placement.

## Modules (`src/`, each independently runnable)

1. **`fetch_equalized.py`**: downloads every report PDF into
   `data/raw/equalized/` (gitignored). Writes `data/raw/equalized/manifest.json`,
   one entry per file: report year, URL, retrieval timestamp (UTC), bytes,
   sha256, and the CKAN `last_modified`. It re-downloads only when the sha256
   differs. It fails hard if the CKAN listing has fewer years than the manifest
   (a year vanished).
2. **`parse_equalized.py`**: turns the PDFs into
   `data/processed/equalized_long.csv` with columns `report_year,
   taxation_year, muni_type, muni_name_raw, class, value, was_blank,
   source_file, page`. It detects the
   column set from the header on each page (7 or 8 value columns) rather than
   assuming it. Image-only years (reports 2009, 2010) are **listed in the output log as
   skipped, with the reason**, and never silently absent.
3. **`build_share_series.py`**: joins the long table to `regions.csv` through
   `eq_aliases` and writes `data/processed/core_ring_share.csv`, one row per
   `(region, report_year, basis)`, with columns `core_value, ring_value,
   core_share, n_members_found, n_members_expected`. It also writes a
   per-municipality file, `member_assessment.csv`. Both are committed: the first so CI
   runs the reproduction test against it, the second as the source of the Calgary CMA
   note (DECISIONS 2026-12-23). A rebuild that moves a value shows up as a diff.
   Before writing, `check_continuity` fails the build on a ring member whose
   basis value spikes and reverts (at least 40% off its neighbours' midpoint, with
   the neighbours agreeing within 30%), drops to zero, or jumps at least 40% in the
   newest report year. Each flag must also move the core share by at least
   0.25 pp. The core is not checked. Printed values that have been inspected are
   listed in `KNOWN_ANOMALIES` and logged as warnings. An entry that stops firing
   also fails. Before the check, `apply_corrections` replaces the printed values
   listed in the committed `data/corrections.csv` (FIR-verified; DECISIONS
   2026-10-02). It fails if a listed printed value is no longer what the report
   gives. `member_assessment.csv` keeps the printed value in `printed_value`, and
   `core_ring_share.csv` names each corrected cell in `basis_note`. Sizing: `docs/FINDINGS_quick_audits_2026-09-28.md` §#4.
   Rows from the capped 1998–1999 reports (taxation 1997–1998; `CAPPED`) stay in the
   file and add "capped (1998-1999 reports) …" to `basis_note`. They are not on the
   2000+ basis and understate the core, so **the headline series starts at taxation
   1999**: a chart filters `taxation_year >= 1999` and may show the two capped years
   only as marked, separated points (DECISIONS 2026-11-25; `docs/ASSUMPTIONS.md` A2).

Phase 2 (FIR):

4. **`fetch_fir.py`** → `data/raw/fir/` + manifest (as `fetch_equalized.py`).
5. **`fingerprint_fir.py`** → the committed `data/fir_schema.json`: every
   sheet's header, code row, row count and row YEARs; pinned by
   `tests/test_fir_schema.py`.
6. **`parse_fir.py`** → `data/processed/fir_long.csv` (committed, so CI runs
   the cross-checks in `tests/test_parse_fir.py`): one row per member, FIR year
   and line, for the transfer lines (decision 9 as amended), the EA subtotals
   (1997+) and POPL, with the file and sheet each came from. **FIR year Y
   carries equalized REPORT year Y** (taxation year Y−1); see
   `data/DATA.md` §"Parsed (2026-10-02)".
7. **`fetch_population.py`** → `data/raw/population/` + manifest, and
   `data/processed/population.csv` (committed, so CI runs
   `tests/test_population.py`): StatCan 17-10-0155, one row per member per
   year 2001–2025, with the estimate status and release date, and
   `population_asof` on each year's boundaries from `data/annexations.csv`
   (§"Population basis"). 1997–2000 are appended by
   **`backcast_population.py`** (modelled; `tests/test_backcast_population.py`).
8. **`build_transfers.py`** → `data/processed/transfers_per_capita.csv`
   (committed; `tests/test_build_transfers.py` recomputes every row): total
   provincial transfers per member and per region core/ring, 1997 onward,
   nominal dollars. `per_capita` = transfers ÷ population; the ring's value is
   its totals' ratio. `per_capita_5yr` = five years' transfers ÷ five years'
   population (from 2001). Absorbed villages' FIR rows count toward their
   member (`regions.csv` `absorbed_fir_codes`).

Every module writes structured (JSON-lines) logs, not prints, and takes its
paths from arguments with repo defaults.

## Guards (no silent drops)

- **Row reconciliation:** for every parsed municipality row, the sum of the
  classes equals the Grand Total **exactly**. Any mismatch fails the parse.
- **Membership completeness:** every `regions.csv` member must be found in
  every parsed year, or the build fails and names the missing member and year.
  The spike's Beaumont/Devon 2012–2016 miss is exactly the defect this catches.
  An alias that matches two rows also fails.
- **Denominator sanity:** each report's type-subtotal rows, where present,
  equal the sum of their member rows (checks that no row was lost on a page
  break).
- **Download completeness:** the number of manifest entries equals the number
  of CKAN resources whose name matches the report pattern.

## Acceptance criteria

1. `core_ring_share.csv` has 16 report years × 2 regions × 3 bases, with
   `n_members_found == n_members_expected` in every row. The 2009 and 2010
   report years are recorded as skipped (image-only).
2. **Reproduction check** (the pipeline's first data test,
   `test_reproduces_upe01548`): Edmonton `nr_linear` is within ±1.0 percentage
   point of 60% for taxation year 2022 (report 2023). The spike gave 59.6%.
   Taxation year 2010 (report 2011; the spike gave 71.1%) must be ≤ 72%,
   consistent with the City's decline from its 2008 anchor. *Replaced
   2026-10-19 by the assessment-year fit in §"Phase 1c".*
3. **Year semantics** are carried as the `taxation_year` column (see §"Year
   semantics").
4. Unit tests run on synthetic fixtures only, offline (CI installs nothing
   beyond `requirements-ci.txt` plus whatever a test genuinely needs):
   alias join, both column layouts (7 and 8), reconciliation failure,
   missing-member failure, double-match failure. The reproduction test reads
   the real processed file and is skipped (with a reason) when the file is
   absent.
5. `DATA.md`, `DATA_ISSUES.md` (the 2009–2010 image-only PDFs, which are worth
   telling the publisher about) and `DECISIONS.md` are updated. Decision 10's
   row gains its test id.

## Every output carries its basis

This follows the CLAUDE.md rule on cross-municipality numbers. Each share row
and every later chart label states:

- equalized, not raw
- the class basis id
- "2025 board membership applied to all years"
- report year and assessment year

A share with no basis is a wrong number that looks right.

## Chart text for the core share (decided 2026-11-25)

Audit #1's remedy (`docs/FINDINGS_headline_share_2026-11-13.md` §Recommendation),
chosen in full by Peter. Drawn first in `notebooks/01_first_look.py` §1–1c; the
Phase 4 app reuses the same text.

- **Every chart of the share** carries this caveat, figures computed from
  `core_ring_share.csv` (core `nr` value, taxation 2015 → 2025):
  > Share of assessed value, not of buildings or businesses. It falls when
  > ring property gains value faster than core property, through new
  > construction or through revaluation. Most of the fall came after 2015,
  > when the core's non-residential assessment fell in dollar terms in both
  > cities (Edmonton −6%, Calgary −15%, 2015–2025) while the ring's rose.
- **The headline starts at taxation 1999**; 1997–1998 appear only as marked,
  separated "capped" points (DECISIONS 2026-11-25).
- **Companion views:** core and ring `nr` value indexed to 1999, in 2025 dollars
  (taxation year T deflated by T−1's CPI, `data/DATA.md` §"StatCan — CPI"), and each ring member's change in share of the regional
  total, 1999 → 2025, which sums to the core's fall.
- **Any `nr_all` chart** says the Industrial Heartland's Strathcona and
  Sturgeon carry most of Edmonton's fall on that basis (about 95% from 1999).
- **Not built:** a series "excluding the Heartland members" (it moves the `nr`
  fall by 3.5%).
- **Any `nr_linear` chart of Edmonton that spans 2006–2010** says the rise there
  is a change in mix (TODO T-9; figures computed in `notebooks/01_first_look.py` §1,
  2006 → 2010, the PDF years either side of the FIR fill):
  > nr + linear, Edmonton: the core's share rose 4.0 pp from 2006 to 2010, against
  > 1.0 pp on nr. Market non-residential value roughly doubled on both sides while
  > regulated linear property grew 21%, and linear is 38% of the ring's base on
  > this basis against 8% of the core's. Had linear grown like market value, the
  > rise would have been 1.2 pp: a change in mix, not a data break.

  The counterfactual grows each side's linear at that side's market-NR rate. The
  notebook asserts it keeps under half the rise, so the claim fails loudly if the
  data stops supporting it.
- **Any chart of Calgary's share level** names the CMA difference (TODO T-16;
  `docs/FINDINGS_headline_share_2026-11-13.md` §"Follow-up 2026-12-04: the CMA
  variant"; figures computed in the same cell):
  > Calgary's StatCan CMA leaves out Foothills County, Okotoks and High River.
  > Without those three the core's nr share sits 1.5–2.4 pp higher in every year, with
  > about the same fall (12.1 pp against 12.9, 1999–2025).

  Reworded 2026-12-23 from "On that definition": the CMA also takes in Crossfield,
  Irricana and Beiseker, which the figures don't, and with them the lift is
  1.2–2.1 pp (FINDINGS, same section).

  Edmonton's charts carry only "2025 board membership applied to all years": its
  CMA was not measured.

## Phase 1b (built 2026-09-28)

The 1998–2007 reports (publication `1844032`) extend the series back to
taxation year 1997. The gap for taxation years 2007–2009 stays, because
reports 2008–2010 are image-only.

- **Fetch:** `fetch_equalized.py` reads both CKAN packages, each with its own
  resource-name pattern. A report year listed by both fails.
- **Layouts:**
  - Reports 2005–2007 use the 2011+ layout unchanged.
  - Reports 1998–2004 print 4 classes plus the total. Their class set is
    residential including farmland, NR, M&E and linear, and M&E prints left
    of linear.
  - Old-layout columns are named from the header's x-positions, never assumed,
    and are stored under two new classes: `residential_incl_farmland` and
    `nr_incl_railway`.
- **Railway is inside the old NR column.** The evidence is Jasper National Park:
  - I.D. No. 12 in the 2005 report: NR 7.2M, railway 5.6M, linear 10.9M.
  - The same I.D. in the 2004 report: NR 17.4M, linear 10.8M, and no railway
    column.
  - Linear matches across the two years, so the 5.6M of railway can only sit
    inside the 2004 NR figure. Beaver County agrees.
- **Bases for 1998–2004 reports** (`build_share_series.OLD_BASES`):
  - `nr_linear` and `nr_all` map exactly.
  - `nr` is NR including railway, and its `basis_note` says so.
  - Railway was 0.03–0.6% of NR in the 2007–2019 reports, so it moves a core
    share by about 0.1 pp at most.
- **Split rows:** the 1998 report prints "City of Calgary (Part II)" as a second
  Calgary row. A `+`-prefixed alias in `regions.csv` sums it into Calgary. It is
  logged, and a non-`+` duplicate still fails.
- **Guard:** the parser rewrite left the 2009–2026 rows of
  `equalized_long.csv` byte-identical, which was checked against a pre-change
  copy. The committed `core_ring_share.csv` only gained rows.

## Phase 1c (built 2026-10-19): the 2008–2010 gap filled from FIR

- `build_share_series.py --fir data/processed/fir_long.csv` fills the report
  years in `FIR_FILL = {2008, 2009, 2010}` from FIR's EA lines:
  - 08275 → `nr`, 08265 → `nr_linear`, 08290 → `nr_railway`;
  - 08295 → `nr_cogen_me`, 08270 → `me`;
  - 08280 and 08285 → residential and farmland.
  - Blank railway and co-gen values count as 0.
- The build fails if:
  - a fill year also has PDF data;
  - a member is missing from FIR;
  - any year in the span has neither source.
- Both outputs gain a `source` column (`pdf` | `fir_ea`). Filled rows add
  "from FIR EA schedule (revised vintage …)" to `basis_note`.
- **Basis:** FIR is the revised vintage, not the original report. Next to the
  gap it is within 0.21 pp of the PDF series, and the guard's bound is 0.3 pp
  (`docs/ASSUMPTIONS.md` A4).
- **The City anchor, now testable:** UPE01548's 72% (2008) and 60% (2022) fit
  as **assessment years**, report year − 2:
  - Edmonton `nr_linear` is 71.5% at report 2010 and 60.2% at report 2024.
  - The other offsets are worse: label + 1 is 3.8 pp off, label + 3 is 1.0 pp.
  - See `test_reproduces_upe01548` and `docs/DECISIONS.md` 2026-10-19.

## Phase 2c: core-vs-ring property tax rates (built 2026-11-26)

What each side charges on its base (DECISIONS 2026-11-26). `src/build_tax_rates.py`
reads FIR Schedule MR from `fir_long.csv` and writes `data/processed/tax_rates.csv`:
one row per (region, level, unit, taxation_year, class) with `mill_rate, weight,
weight_basis, n_codes, basis_note`. Levels: `member` (the member's own FIR code),
`side` (core, ring) and `region`.

- **Rate:** the municipal general rate only, education excluded. Mills. Levy at
  bylaw time (no supplementary tax).
- **Classes:** `nr` = MR "Non-Residential (including linear)" (1998–2008 the NR
  sheet's 05800); `residential` = MR Residential (1998–2008 the Residential or
  Farmland sheet's 05800). Not built: M&E (its rate column is blank for every
  member 2009–2022, and Calgary prints an M&E rate on a zero taxable base), farmland,
  the "Other" column (Edmonton's apartments; elsewhere annexed, vacant or minimum
  tax). From 2025 the `nr` base adds MR's small-business column (10036) at its own rate
  (Beaumont's NR base is mostly filed there; DECISIONS 2026-11-29).
- **Pooled rate** = Σ(rate × base) ÷ Σ base: the single rate raising the same levy
  on the combined base. Absorbed municipalities pool with their own rate and base;
  an all-zero placeholder row is skipped; Entwistle 2000 (no base in the next
  report) pools at Parkland's rate, logged.
- **Base:** FIR equalized assessment for the same taxation year, i.e. report T + 1
  (§"Year semantics"; confirmed 2026-11-26: MR's taxable assessment for year T sits
  a median 2% from equalized report T + 1 and 6% from report T), lines
  08275+08265+08290 for `nr` and 08280 for `residential`, through taxation 2024.
  2025–2026 use MR's taxable assessment (`weight_basis = taxable`). In 2024 the two
  bases give pooled rates within 0.13 mills of each other.
- **Calgary 2001 FIR NR** (1.62B, a dropped digit) is replaced by its own total minus
  its other components (16.23B; the PDF prints 16,560M).
- **Foothills 2024 MR rates are replaced** (DECISIONS 2026-11-27): MR's levy is 1.56×
  (NR) and 1.99× (residential) what FIR Schedule K(1) says was levied, while 2023
  and 2025 agree within 0.5%. NR takes the Regional Dashboard's 8.86 mills;
  residential takes K(1) levy ÷ MR assessment (3.63). The Calgary ring's 2024 NR rate
  moves from 8.38 to 7.96 mills. The affected rows say so in `basis_note`.
- **Chestermere 2018 and 2020 NR MR rates are replaced** (DECISIONS 2026-11-28) by
  the tax rate bylaws' general municipal main-class rates: 2018 residential 5.593784
  and NR 7.757934 (Bylaw 013-18; MR prints 8.1641 and 15.3562), 2020 NR 7.270527
  (Bylaw 016-20; MR prints its vacant-land sub-class rate, 17.92031). The Regional
  Dashboard repeats MR's values, so its check could not see these; FIR Schedule K(1)
  levies found them. The Calgary ring's 2018 rates move 4.13 → 3.93 (residential) and
  7.95 → 7.80 (NR); 2020 NR 8.39 → 8.17. The affected rows say so in `basis_note`.
- **Morinville 2021 and Stony Plain 2023 NR MR rates are replaced** (DECISIONS 2026-12-01):
  Morinville 8.349080 (Bylaw 9/2021; MR prints the vacant NR sub-class rate, 11.85101),
  Stony Plain 8.4478 (Bylaw 2672/TAX/23 general municipal + protective services; MR prints
  5.47211). The Edmonton ring's NR rate moves 8.829 → 8.804 (2021) and 9.213 → 9.271 (2023).
- **Years:** 1998–2026 without 2001 (FIR has no 2001 Schedule MR). The headline
  starts at 1999, as for the share (DECISIONS 2026-11-25).
- **Checks:** FIR's NR rate matches the Regional Dashboard for every member-year
  except the dashboard's summed-rate years and Foothills 2024, where MR is wrong
  (`tests/test_parse_fir.py`); the Foothills 2024, Chestermere 2018 / 2020, Morinville 2021 and Stony Plain 2023 replacements; no member rate ≥30% off its neighbours' midpoint for one year (one explained: Fort Saskatchewan residential 2008); levy = rate × assessment 2023–2026; each member's residential rate against FIR
  Schedule K(1) residential taxes ÷ equalized base, 2009–2024, within 0.55 mills of the
  year's median, with 13 member-years held as explained K(1) artefacts; the output
  reproduces from `fir_long.csv`; the weight switch; the Calgary 2001 residual
  (`tests/test_build_tax_rates.py`).
- **Leduc-annexed parcels (A15):** land Edmonton annexed from Leduc County and the Town
  of Beaumont in 2019 is taxed at the lower of Leduc County's and Edmonton's rates for
  50 years, unless the owner subdivides, redistricts, connects to City water or sewer,
  or gets a permit for certain uses (City reports FCS00021rev, FCS00406; OIC 359/2018
  ss. 4–5, OCR text). The core rate is applied to the whole core base anyway:
  Leduc County's NR base shows no drop at the annexation (5.37B → 5.47B, 2018 → 2019),
  so the annexed NR base is at most ~0.2B, which moves the core rate by ≤ 0.08 mills.
  Beaumont's NR base (under 0.2B) also grew that year. The OIC's "Discovery Lands" pay
  Leduc County's rate outright to 2043, which is the same thing here: Leduc County's
  NR rate is below Edmonton's in every year 2018–2026 (`tax_rates.csv`). Re-tested
  2026-12-06 against FCS00406's text (T-17).
- **Not in this phase:** a forecast of the pooled rate (the scenario below holds rates), and any revenue-sharing
  agreement that a pooled rate would misstate (annexation compensation, ICFs).

## Phase 2c scenario: the pooled NR rate under base shift (built 2026-11-27)

What happens to the region's pooled non-residential rate if every member keeps its
2026 rate and the base keeps moving from core to ring at its recent pace
(DECISIONS 2026-11-27). `src/project_tax_rates.py` reads `tax_rates.csv` and writes
`data/processed/tax_rate_scenario.csv`. A scenario, not a forecast: rates are held.

- **Model:** region = s × core + (1 − s) × ring, the two-block form of the pooled
  rate (exact for every built year, `tests/test_project_tax_rates.py`). Core and
  ring rates are the 2026 pooled rates; the ring's member mix is frozen at 2026.
- **s** = the core's share of equalized `nr` assessment (`weight`), taxation years
  through 2024 only: taxable weights don't compare across municipalities. An OLS
  line over each fit window (2015–2024; 2020–2024, after every core annexation);
  the projection reads off the fitted line for 2026–2035. Inflation cancels.
- **Check:** the fitted 2026 rate sits within 0.16 mills of the built 2026 rate
  (which uses taxable weights), both regions, both windows.
- **Rejected:** projecting each member's base at its own growth rate. Over 11 years
  the fastest-growing members dominate (Calgary's core share 0.83 → 0.63 in the
  2020 window), and Rocky View's 2023–2025 rise is still unchecked (TODO).
- **Not projected:** residential. Core and ring rates are close, so the region's
  rate moves ≤ 0.05 mills to 2035 in every window.

## Phase 3: boundaries and events (decided 2026-12-06)

The map layer of the timeline: a polygon for every member in every year, and a
table of dated events to annotate the playhead. Phase 4 draws both.

### Boundary basis: the core-vs-ring line is exact every year

The equalized assessment is on each year's own boundaries (§"Population
basis"), so the map follows it where it matters: **the core-vs-ring line is
each year's real line; lines between two ring members are as of 2025.**

- **Core, year T** = the core's 2025 polygon minus every piece it annexed after T.
- **Ring member, year T** = its 2025 polygon plus every piece it lost to the core
  after T.
- Boundaries between two ring members (Beaumont from Leduc County in 2017, say)
  don't change either side's total, so they stay at 2025's. The map's caption
  says so: geometry states its basis like any number.
- Area math is in EPSG:3400; the browser gets EPSG:4326 (GeoJSON).
- **A county is its polygon minus what it encloses** (found 2026-12-06). The
  GoA's MD/County and Specialized polygons have no holes, so each county is
  drawn minus every city, town, village, summer village and First Nations
  reserve inside it. Hamlets and urban service areas stay in their county.
- **Who lost each piece** is `data/boundary_pieces.csv`: one row per piece taken
  after 1997, with its year (the population rule's July 1 year where the date is
  known), the ring member, its clipped area and the source. Two 2023 Calgary
  rows rest on adjacency until their Orders are read (A22).
- **Snapshots are the core only.** The 1982 annexation's losers are not split,
  so 1980 and 1982 draw Edmonton alone. The city layer leaves out the river bed;
  1980 keeps the river within 150 m of the 1980 city and drops the rest.
- **Rejected:** each year's real boundaries for every member (StatCan's
  boundary files are 403 to this box, and AltaLIS's archived snapshots start
  in 2014); the 2025 polygons for every year (puts the 2019 Leduc land inside
  Edmonton for 1997–2018, against the assessment's basis).

### Sources (checked 2026-12-06)

- **2025 polygons, all 21 members:** Government of Alberta map service
  `geospatial.alberta.ca/titan/rest/services/boundaries/` (OGL-Alberta, served
  in EPSG:3400). Cities are `municipal_communities_public` layer 5 and towns
  layer 3; Strathcona County is `municipal_boundary_public` layer 1
  (Specialized Municipality); counties are layer 3. Every member matches by its
  `regions.csv` `fir_code` to exactly one polygon (the `*_CODE` attribute).
- **Core annexation pieces:** each city's own history layer.
  - Edmonton, `data.edmonton.ca` c2wd-nyfn "Boundary (Annexation) History": 36
    dated polygons since 1892, including 1982 (359.23 km²), 2019-01-01 from
    Sturgeon County (0.16 km²; moved no people, so absent from
    `annexations.csv`; the layer prints 2018-06-18, corrected in the build) and 2019-01-01 from Leduc County (83.1 km²). It has no
    1978 row, consistent with O.C. 700/81 disapproving LAB Order 9241.
  - Calgary, `data.calgary.ca` g9nd-fuwf "Historic City Annexation": 62
    polygons, with `year_annexed` and `year_withdrawn` (annexations in 2005,
    2007, 2011 and 2023 inside the data years; withdrawals in 1993, 2011, 2023).
  - These replace building the 1982 polygon from the Board Orders' legal
    descriptions (the plan until 2026-12-06). The Orders become the check.
- **To check in the build, not yet done:**
  - Edmonton's GoA polygon is 782.1 km² (the service's area); the city layer's
    listed areas sum to 773.15 km² through 2019, with three "Separation" rows
    that a sum cannot net out. Measure the union instead, and explain the gap.
  - The 1982 union against the 700.6 km² in the T-2 notes, and spot-checks
    against Schedule B of O.C. 538/81 as amended by O.C. 1230/81.
  - The city layers' terms of use. Both portals render them in JavaScript, so
    they could not be read from the box. The licence and the attribution
    sentence are quoted from the terms before any city geometry is committed;
    they add a carve-out to `LICENSE` and a sentence to the page
    (`tests/test_license.py`, `tests/test_no_runtime_deps.py`).
  - Which member lost each Calgary annexation that `annexations.csv` lacks
    (no people moved): from the Board Order, not from adjacency.

### Outputs

- `src/fetch_boundaries.py`: the GoA polygons for the 21 members and both city
  layers into `data/raw/boundaries/`, with the retrieval date.
- `src/build_boundaries.py`: one GeoJSON per region in `data/processed/`, one
  feature per member and period: `member_id, side, valid_from, valid_to,
  basis` (`year_line` or `snapshot`). Periods cover 1997–2025, plus Edmonton
  snapshots for 1980 and 1982 (history only; no numbers attach to them).
  Simplified once with shapely's `coverage_simplify` over faces (each 2025
  member minus its pieces, and each piece), then each year's members are
  dissolved from the faces: shared edges stay shared, and a member whose line
  never moved is one feature. Vertices are rounded to 5 decimals. Adds
  `shapely` and `pyproj` to `requirements.txt`.
- **Ring orientation:** d3-geo reads rings in the opposite winding to RFC 7946
  and draws an RFC-wound polygon as the whole globe minus the polygon. The
  build writes d3's order, and a test checks it.
- `data/events.csv`, hand-built: `date, precision, region, kind, title, source`,
  in date order. `region` is `edmonton`, `calgary` or `both` (a province-wide
  event, drawn in both panels); `kind` is `filing`, `order`, `annexation`,
  `withdrawal`, `planning` or `funding`. Every core piece in
  `data/boundary_pieces.csv` has its `annexation` or `withdrawal` event, on its
  effective date when the table has one, else in its year.
  `precision` is `day`, `month` or `year`, and a date is quoted at the
  precision its primary source gives (T-2): the annexation filing is `1979-03`
  (month), the regional planning commission's dissolution `1995` (year).
  `source` is a primary document. LAB Order 9241 is not an event (disapproved
  by O.C. 700/81). Events are factual annotations, never claims about why
  (2026-09-30 row).

### Guards (written before the code they protect)

- Every member has exactly one polygon in every year 1997–2025.
- Core and ring overlap, and gaps between them, stay under a tolerance sized
  from the real data before it is set.
- Each piece a ring member gets back has its annexation polygon's area.
- Every core annexation in `annexations.csv` has a polygon in its year, and
  every annexation polygon names the member that lost it.
- The 1982 Edmonton union against 700.6 km².
- Ring orientation as d3 reads it.
- `events.csv`: a source on every row, a valid precision that matches the
  date's form, no Order 9241, and an event for every core piece
  (`tests/test_events.py`).

## Phase 4 runtime: no third-party dependency (decided 2026-12-05)

Phase 4 is the static map app. Everything the page loads (scripts, styles,
fonts, data, map tiles) is served from this repo's site: no CDN, no tile server,
no third-party API. Libraries are vendored into `web/vendor/` with the version in
the file name, and fonts are vendored with them. That is how `edmonton-tax-viz`
ships its map today (MapLibre, deck.gl and Source Sans 3 in `web/vendor/`, no
basemap).

- **Why.** The app keeps working when a third party changes, rate-limits or shuts
  down, and a reader's visit is not reported to anyone. No API keys are needed.
- **Allowed:** a plain `<a href>` out, e.g. to a licence page or the repo. A link
  the reader chooses to follow loads nothing.
- **Basemap:** none in v1. A later basemap is self-hosted vector tiles, and if
  it is OSM-derived it brings the OSM attribution with it.
- **Vendored libraries are not scanned.** Their requests are driven by the
  config the page passes them, which is scanned. A library that phones home by
  default would get through, so the library choice is the guard there. Since
  2026-12-06 that choice is d3 (§"Phase 4 renderer" below), and a test holds
  `web/vendor/` to it.
- **Attribution.** `web/index.html` carries these sentences, quoted from the
  licences (fetched 2026-12-05):
  - `Contains information licensed under the Open Government Licence – Alberta.`
    The licence prescribes this statement when information from several
    providers is combined, as here (Municipal Affairs, FIR, AltaLIS).
  - `Adapted from Statistics Canada, <product>, <reference date>. This does not
    constitute an endorsement by Statistics Canada of this product.` This is the
    Statistics Canada Open Licence's notice for a value-added product
    ("Acknowledgment of Source" (b)). Population and CPI come from StatCan.
  - `Contains information licensed under the Open Government Licence – City of
    Edmonton.` and `… – City of Calgary.`: each city licence's own statement
    (read 2026-12-06), since the boundaries derive from both cities' layers.
  - OSM: only once an OSM-derived layer is used.
- **Rejected:** MapLibre from a CDN (a version can change under us, and every
  visit is logged by the CDN); a hosted basemap (keys, usage limits, and every
  visit is sent to the tile host).
- **Guard:** `tests/test_no_runtime_deps.py`. Any absolute or protocol-relative
  URL in a page file under `web/` (HTML, JS, CSS, JSON, SVG; not `web/vendor/`)
  fails, except an `<a>` tag's `href` and an XML namespace URI. The check is
  blunt on purpose, and a new exemption is a decision. Run against
  `edmonton-tax-viz/web/` (2026-12-05), its map page passed. Its nbconvert
  notebook pages failed: they load `require.js` from cdnjs, a real third-party
  load. URLs in their CSS comments, and one source URL stored as a JSON value,
  were flagged too. So if this project publishes notebooks or data files
  carrying source URLs under `web/`, decide the exemption then. Fixture
  tests prove the scan fires (every mutation tried went red), and the real-tree
  tests read `web/` since 2026-12-23. If a build step later writes a
  separate output directory (`docs/WEB_CACHE_BUSTING.md`), scan that output
  too.

## Phase 4 renderer: SVG with vendored d3 (decided 2026-12-06)

**Map first.** Decision 3's output is the map app, and it comes next: Phase 3
(boundary snapshots and the events table), then Phase 4. A charts-only site
first is not built.

**v1 draws SVG with d3**, one vendored file: `web/vendor/d3-7.9.2.min.js` (d3
7.9.2 UMD, ISC, 281 KB, 92 KB gzipped). d3-geo draws the boundaries, hand-written
d3 SVG draws the charts, and one playhead (the selected year) drives both.
Edmonton ⇄ Calgary is two SVG panels built by hand, side by side on a wide
screen and stacked on a phone. No WebGL, no deck.gl, no `maplibre-gl-compare`.
MapLibre 6 (ESM) returns only with a later basemap. Hosting stays GitHub Pages.

- **Why.** v1 has no basemap, and the map is about twenty municipal polygons a
  year (13 EMRB + 8 CMRB members), which SVG draws without a WebGL library. The charts need a library
  anyway, and d3 covers both, so the page ships one library, not three. The
  checks behind this (npm registry and unpacked tarballs, 2026-12-06):
  - d3 7.9.2's `d3.min.js` holds no fetch URL: only XML namespace URIs and its
    `https://d3js.org` header comment. `d3.json` and friends fetch only what
    the page passes them, and the page is scanned.
  - deck.gl 9.4.2's `dist.min.js` (2.09 MB, 580 KB gzipped) defaults to loads
    from third parties: loaders.gl workers from `unpkg.com`, Draco decoders from
    `www.gstatic.com`. Keeping it would mean configuring each of those off.
  - MapLibre 6.21.0 ships only ES modules (`maplibre-gl.mjs` 302 KB + worker
    150 KB gzipped). Its bundles hold only link-style URLs, no fetch targets.
  - `@maplibre/maplibre-gl-compare`'s only release is 0.5.0, from 2021.
  - GitHub Pages answers Range requests (`206`, `accept-ranges: bytes`), so a
    later PMTiles basemap can be served from Pages.
- **Rejected:** `edmonton-tax-viz`'s MapLibre 4.7.1 + deck.gl 9.0.38 (WebGL and
  two libraries to show about twenty polygons, and deck.gl's third-party defaults);
  `edmonton-civic-map`'s MapLibre 6 native layers (needed only with a basemap);
  the compare plugin (unmaintained since 2021); Observable Plot for the charts
  (a second library beside d3).
- **Guard:** `tests/test_no_runtime_deps.py::test_vendored_scripts_are_the_chosen_library`.
  Any script in `web/vendor/` (`.js`, `.mjs`, `.cjs`, `.wasm`) other than
  `d3-<version>.js` / `d3-<version>.min.js` fails, so a new library is a
  decision, not a file drop. Fonts and licence files are not scripts and pass.
  The fixture test
  `test_vendor_check_flags_any_library_but_versioned_d3` is the proof it fires.
- **Licence:** d3 is ISC. Its notice goes with it in `web/vendor/`, and the
  `LICENSE` carve-out for vendored libraries lands with the first vendored file
  (2026-12-05 licence row).
- **Source:** the stack re-check round of 2026-12-06 (prompt, reply and the
  verification note are in the out-of-repo research folder,
  `stack_check_2026-12-06/`).

## Phase 4 build: the v1 map app (decided 2026-12-22)

One static page: Edmonton's region and Calgary's side by side, one year slider
driving both. Each panel is a map with the core's share of the region's
non-residential assessment charted under it. Runtime and renderer are the two
sections above.

### What v1 shows

- **v1 is the map, the headline share and the events.** The share is the `nr`
  basis of `core_ring_share.csv`. Transfers, spending, tax rates, the scenario
  and the companion views in §"Chart text" wait for a later version; the caveat
  and the Calgary CMA note in that section are required from v1.
- **The map colours the two sides, core and ring, in two hues, and encodes no
  number.** The share is on the chart. In 2025 the core holds 61% of Edmonton's
  base and 83% of Calgary's, which leaves 39% and 17% spread over 12 and 7 ring
  members: a share choropleth would be one dark polygon among pale ones, and it
  would invite a member-by-member reading when the question has two sides.
  Rejected: a choropleth of member share.
- **Member names stay reachable**, since the colours don't carry them: hover, tap
  or keyboard focus names a member, and each panel lists its members as text.
- **Both panels share the one slider**, every year 1997–2025. This amends
  decision 7 (a single-point-in-time split screen): Calgary's boundaries and
  share now cover every year on the same basis as Edmonton's, so freezing it
  would hide data we have. The two share charts use one y scale, labelled, so
  the levels compare by eye.
- **1997 and 1998 are selectable, but marked "capped"** and drawn apart from the
  line, which starts at 1999 (DECISIONS 2026-11-25).

### The slider and its events

- **Stops:** `Before 1997`, then 1997 to 2025. It opens on 2025. A native range
  input, so the keyboard works, with the stop's name as its spoken value; a play
  button steps from 1997 to 2025 and skips `Before 1997`. It never starts by itself.
- **`Before 1997`** holds the 6 of 16 events dated 1979 to 1995, among them the
  1982 annexation that is decision 6's backbone. Edmonton's panel draws the
  1980 city inside the 1982 one (the two core-only snapshots). Calgary's
  has no boundary before 1997 and says so. Neither panel shows a share: the
  assessment series starts at 1997, and the page says that instead of leaving a gap.
- **Ticks mark the years that have events**, one per year per panel (Calgary has
  two events in each of 2011 and 2023). **Selecting a year lists its events as
  text** under that panel, each with its source and its date at the table's
  precision. A tick is a mark, not a button: at 390 px a year is about 12 px wide, under a
  44 px tap target.
- **Events say what happened, never why the share moved** (2026-09-30 row).
- **Prior art** (looked up 2026-12-19): video seek bars put chapter marks on the
  track (YouTube, Brightcove, THEOplayer), and Highcharts Stock puts event flags
  on a time axis. Map time sliders (Our World in Data, amCharts) showed no event
  marks. No product was found that combines a map, a year slider and event marks.
- **Rejected:** starting the slider in 1979. It would add 18 stops with no
  share and no yearly boundaries.

### Data the page loads

`src/build_web_data.py` writes `web/data/` from committed files only. Its output
is committed, so CI can rebuild and compare it.

| File | Holds |
|---|---|
| `web/data/boundaries_edmonton.json`, `web/data/boundaries_calgary.json` | the features of the committed boundary files, unchanged |
| `web/data/panels.json` | per region: members (`muni_id`, `name`, `role`), the `nr` rows (`taxation_year`, `core_value`, `ring_value`, `core_share`, `capped`, `source`, `basis_note`), the figures the caveat quotes, Calgary's CMA note figures (`cma`), and the events (`region` = that region or `both`) |

Every number in the page's text is read from `panels.json`, not typed into the HTML.

### Guards (written before the code they protect)

- `web/data/` equals a fresh build from the committed inputs.
- Every region has 29 `nr` rows, 1997–2025, equal to `core_ring_share.csv`, and
  exactly 1997 and 1998 are `capped`.
- Every year 1997–2025 selects one polygon per member; `Before 1997` selects
  Edmonton's two snapshots and none for Calgary.
- Every event the build is told to draw reaches its panel, and a `both` event
  reaches both; every event left out is counted in the build's log.
- The page carries the share caveat, the Calgary CMA note and "2025 board
  membership applied to all years".
- The existing `tests/test_no_runtime_deps.py` and `tests/test_license.py`.

The first four are in `tests/test_build_web_data.py`, and `tests/test_page_model.py`
checks the page: it runs `web/model.js` in Node, stop by stop, compares the caveat and the
CMA note with §"Chart text for the core share (decided 2026-11-25)", and fails on a
number typed into the HTML; the build also stops when the
caveat's wording is no longer true of the data (the core fell and the ring rose in
dollars after 2015, and most of the share's fall came after it).

### Order of work

1. `src/build_web_data.py`, `web/data/` and their guards. Built 2026-12-23, with a
   placeholder `web/index.html` that holds only the licence attributions.
2. The page, built 2026-12-23: `web/index.html` (all the text), `web/model.js` (what a
   stop shows, no DOM), `web/app.js` (drawing), `web/styles.css`, and d3 in
   `web/vendor/` with its notice and `LICENSE` carve-out 3. Event ticks sit on each
   panel's chart, on the same years as its line. Both maps share one scale. Checked in
   headless Chromium at 390 px and 1200 px, by keyboard, with reduced motion.
3. The GitHub Pages deploy, built 2026-12-23: `scripts/build_site.py` stamps the script
   and stylesheet URLs (`docs/WEB_CACHE_BUSTING.md`), `tools/verify_page/verify.js` drives
   the built page in Chromium and WebKit, and `.github/workflows/deploy.yml` publishes it.
   Since 2026-12-25 (Peter) a push to `master` that touches the page publishes it; it can
   still be started by hand. On a PR that touches the page it builds and checks, and
   publishes nothing. A failed browser check leaves the last good site up.

### Settled 2026-12-23 (Peter)

- **The Calgary CMA note's figures come from `member_assessment.csv`, now committed.**
  The note needs each member's `nr` value through 2025 and the page may not hold
  typed-in numbers. The build stops if the members stop summing to the share series, or
  if "higher in every year" or "about the same fall" (within 1 pp) stops being true.
- **The hand-built tables** (`annexations.csv`, `boundary_pieces.csv`, `events.csv`)
  stay in `LICENSE` carve-out 2.
- **The two `funding` events** (2020 policing regulation, 2024 LGFF) stay in
  `events.csv`, and v1 doesn't draw them: it charts neither policing nor transfers.

## Out of scope for Phase 1

- OCR of reports 2008–2010 (taxation years 2007–2009): all three are scanned
  images. They are filled from FIR instead (§"Phase 1c").
- The CMA variant (decision 8). Dropped 2026-12-04 (`docs/DECISIONS.md`): it moves Calgary's level, not the trend.
- Any web output.

## Dependencies

`requirements.txt` gains `pdfplumber` (pinned; pandas turned out unnecessary). `requirements-ci.txt`
gains only what the synthetic tests import.
