# TODO

The source of truth for what's left. Read first every session; update in place.

**Format contract** (`tools/todo_archive.py` depends on it): top-level items are
`- [ ]` / `- [x]` lines directly under `## Open work`; `###` sub-headings may
group them; closed items are moved to `docs/TODO_archive.md` by the tool, which
leaves a one-line stub under `## Done`. An open item can be stale — reproduce the
symptom and re-measure the stated cause before acting on it.

**Item IDs** (`tools/todo_ids.py`, checked by `tests/test_todo_ids.py`): each
item line starts `- [ ] **T-12. Title.**`. An ID is never reused or renumbered,
and the `## Done` stub keeps it. `python tools/todo_ids.py --next` gives the next
free one; `--assign` numbers items that have none (the check is off until a repo's
first ID). Sub-steps are cited as
"T-12 step 3". `Owner runs:` lines take no ID.

**By-hand actions** only the owner can do (a command a session's permissions
block, a settings change) go under `### Waiting on the owner`, the first group in
`## Open work`, one line each, so they can be collated across repos with
`grep -n '^- \[ \] \*\*Owner runs:'` (anchored, so this example doesn't match):
``- [ ] **Owner runs:** `<command or action>` — why · confirm: `<check>` · urgency · since YYYY-MM-DD``
The SessionStart hook lists the open ones; run each `confirm:` check and tick
the lines that pass.

## Open work

### Waiting on the owner

- [ ] **Owner runs:** `press Sync in the claude.ai Project for data/DATA.md, docs/BRIEF.md, docs/SCOPE_candidates.md, docs/SPEC_phase1.md` — #49, #52, #53, the Chestermere PR, #70, the T-7, T-5 and T-12 PRs changed them, and the web side can't tell its copies are stale · confirm: the Project's file list shows each path's update time after 2026-12-04 · low (before the next Claude web chat) · since 2026-11-26

### Backlog

- [ ] **T-1. Re-verify every live figure in `docs/SPIKE_regional_lens.md` and
  `docs/SCOPE_candidates.md` before building on it.** Both are dated 2026-07;
  the St. Albert service names embed the year and will have rolled; Strathcona
  publishes a new snapshot yearly. Record retrieval dates in `data/DATA.md`.

- [ ] **T-2. Phase 3 gate: verify the brief's history from primary sources before any
  of it reaches an output.** The research reports cite by
  name, with no URLs. Checked 2026-09-26 against Wikipedia only: 1979 LAB bid,
  Order 14000, O.C. 538/81, 331.1 → 700.6 km², Nisku retained. Found wrong: the
  Leduc annexation is 2019 / 8,260 ha, not 2017 / ~9,500 ha. 72→60% is now
  sourced (UPE01548, 13 EMRB members). Still unchecked: LAB 14000 and O.C.
  538/81 in primary documents, the 1981 10-year tax-base-loss reimbursement,
  the **1995 RPC dissolution** (no primary source; one source conflicts), the
  CSKA $397/capita, and the Police Funding Model figures. Primary sources: the
  Board Orders (open.alberta.ca has MGB 050/18) and the Orders in Council.
  **Fiscal figures from the same reports, also unchecked** (carried over from the
  retired claude.ai spec, 2026-10-01). Check any of these before a chart or
  caption quotes it: the police municipal cost share (one report: 10% → 30% from
  2020, effectively 19% on 2018 costs, reset to 22% for 2026-27; another: "rose to
  30% in 2024"); the LGFF opening envelope ($722M vs $724.2M) and the 2026
  ($800M) / 2027 ($895.3M) envelopes; Calgary's $1.05B downloaded costs and
  $145M 2027 gap (EC2026-0284); the Paquette ledger (about $718M, mostly not
  reconciling to FCS02218; only the 32% non-resident road-use share corroborated).

- [ ] **T-3. Pick an audit** from `docs/AUDIT_LEDGER.md` §"Never audited".
  Candidates #3, #4, #6 and #7 ran on 2026-09-28 (`docs/FINDINGS_quick_audits_2026-09-28.md`).
  #1 ran 2026-11-13 (`docs/FINDINGS_headline_share_2026-11-13.md`), #2 ran 2026-11-20
  (`docs/FINDINGS_equalization_basis_2026-11-20.md`). Nothing else is briefed; the next
  pick is the top of "Never audited".

- [ ] **T-4. Headline share follow-ups** (audit #1; none blocking):
  - a quantity series (new construction vs revaluation) to settle L0 (A12);
  - a City source for Edmonton's 2021–2022 core drop; Rocky View's 2023–2025 rise against the
    county's assessment reports.

- [ ] **T-8. Send the `docs/DATA_ISSUES.md` rows to Municipal Affairs**: the 2026
  subtotal typo, and a request for text-layer versions of the 2008–2010 reports
  (which would close the gap holding the City's 2008 anchor). Mention the 1999
  subtotal rounding and the 2006 row totals (rows added 2026-09-28) in the same
  message; they aren't worth a message of their own. Add the FIR 2024 Foothills
  Schedule MR rates (confirmed wrong against Schedule K(1), 2026-11-27) and Chestermere's
  2018 / 2020 MR rates (row 2026-11-28), and the Beaumont and Devon small-business
  (10036) misfilings (rows 2026-11-29), and the Morinville 2021 / Stony Plain 2023
  NR rates (row 2026-12-01). Status stays NOT SENT until
  one is actually sent.

- [ ] **T-9. Caption the NR+linear rise across the 2007–2009 gap.** Edmonton's `nr_linear`
  share is 67.2% for taxation year 2006 and 71.1% for 2010, while `nr` barely moves
  (75.3% → 76.2%). Market NR more than doubled in those years, while regulated linear
  grew about 25%, and linear is a larger share of the ring's base. It is a
  composition effect, not a data break, but a chart spanning the gap reads as a jump.
  This belongs to the Phase 4 chart text.

- [ ] **T-16. Caption the region definition on every share chart.** Besides "2025 board membership
  applied to all years": Calgary's StatCan CMA, which leaves out Foothills County, Okotoks and
  High River, would put the core's `nr` share 1.5–2.4 pp higher in every year with about the same
  fall (`docs/FINDINGS_headline_share_2026-11-13.md` §"Follow-up 2026-12-04: the CMA variant").
  Phase 4 chart text, with T-9.

- [ ] **T-10. Track A gate — St. Albert licensing.** *(Track A is not in the plan, per
  decision 1 on 2026-09-26: the ask is still worth sending, but nothing waits on it.)* Ask the City whether the
  LandScape ArcGIS service is reusable like its catalogued `data.stalbert.ca`
  datasets or intended for single lookups only. Log the ask and the answer in
  `docs/DATA_ISSUES.md` (status column — "the draft exists" is not sent).
  Until answered: no per-parcel use, never committed.

- [ ] **T-11. Track A — Strathcona multi-unit dedup rule.** Whole-building value is
  repeated per unit on some complexes and not others; naive sum $116.8 B,
  strict dedup $21.3 B (slightly under). A build-time data task, independent
  of licensing — and a `DATA_ISSUES.md` row whether or not Track A proceeds.

- [ ] **T-13. Population 1997–2000.** 17-10-0155 starts in 2001, so `per_capita_5yr` starts in 2005,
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

- [ ] **T-14. Phase 4 architecture pass: propose "no runtime third-party dependency"**
  as a DECISIONS row — every file the browser needs is static in the repo (no
  third-party APIs or tile CDNs), guarded by a test that scans built pages for
  external URLs. Include the attribution line (OGL-Alberta, StatCan Open
  Licence, and OSM if any OSM-derived layer is used). From the retired claude.ai spec.

- [ ] **T-15. Merge gate deps.** `requirements-ci.txt` is pytest-only. Add
  `openpyxl`/`pandas` etc. only when a test needs them; keep it offline.
- [ ] **T-17. Recheck assumptions against council documents.** `docs/ASSUMPTIONS.md`'s
  `Council source` column names Edmonton council documents for A1, A11, A12, A13 and A15;
  all were `not_acquired` on 2026-12-05. `civic-docs-index` queued them as `wanted` that
  day (its `docs/WANTED.md`); the owner fetches them on the laptop. When each text arrives, re-test the row, update its status and `Last reviewed`.
  A11's sources also feed T-2.

## Done

Closed items moved out of `## Open work` live in **`docs/TODO_archive.md`** — one line each below, reasoning there.

- [x] **T-12. Inflation adjustment for the transfers timeline.** — DONE 2026-12-04 · `docs/TODO_archive.md`

- [x] **T-5. CMA variant of decision 8: build it or amend the decision.** — DONE 2026-12-04 · `docs/TODO_archive.md`

- [x] **T-7. Schedule-blind `fir_long.csv` loaders.** — DONE 2026-12-04 · `docs/TODO_archive.md`

- [x] **T-6. NR K(1) triage.** — DONE 2026-12-01 · `docs/TODO_archive.md`

- [x] **K(1) guard (plan first: parser change + an all-member test).** — 2026-11-28 · `docs/TODO_archive.md`
- [x] **Residential and NR sub-class rates left out of the pool.** · `docs/TODO_archive.md`

- [x] **Phase 2c tax rates: notebook section (PR 3).** — BUILT 2026-11-27 · `docs/TODO_archive.md`

- [x] **Owner runs:** — 2026-11-26 · `docs/TODO_archive.md`

- [x] **Headline share: Peter's call on the remedy** — 2026-11-13 · `docs/TODO_archive.md`

- [x] **Capped 1997–1998: Peter's call on the remedy** — 2026-11-20 · `docs/TODO_archive.md`

- [x] **Find a second external anchor at another year** — DONE 2026-10-19 · `docs/TODO_archive.md`
- [x] **Fill report years 2008–2010 from FIR.** — BUILT 2026-10-19 · `docs/TODO_archive.md`

- [x] **Explain the systematic FIR-vs-PDF gap before using FIR as a source.** — 2026-10-17 · `docs/TODO_archive.md`

- [x] **PETER'S CALL — what to do with the classification-unstable spending series.** — DECIDED 2026-10-10 · `docs/TODO_archive.md`

- [x] **Calgary FCSS swings year to year.** — 2026-10-10 · `docs/TODO_archive.md`
- [x] **Unexplained jumps in the spending series** — 2026-10-10 · `docs/TODO_archive.md`

- [x] **PETER'S CALL — per-capita population on each year's boundaries?** — DECIDED 2026-10-03 · `docs/TODO_archive.md`

- [x] **Next session: run audit Q1** — DONE 2026-10-03 · `docs/TODO_archive.md`

- [x] **Where do rural counties record Police Funding Model payments?** — DONE 2026-10-03 · `docs/TODO_archive.md`

- [x] **Phase 2b module (proposal first: a new module).** — LOCKED 2026-10-02 · `docs/TODO_archive.md`

- [x] **Phase 2 transfers: include the four absorbed villages' FIR rows** — DONE 2026-10-02 · `docs/TODO_archive.md`

- [x] **Population module (proposal first: a new module).** — BUILT 2026-10-02 · `docs/TODO_archive.md`

- [x] **Phase 1 omits four dissolved villages that decision 8 merges into members.** — 2026-10-02 · `docs/TODO_archive.md`

- [x] **CSD crosswalk before Phase 2 population.** · `docs/TODO_archive.md`

- [x] **Apply FIR's values to the four kept-as-printed anomalies** — DONE 2026-10-02 · `docs/TODO_archive.md`

- [x] **Phase 2 — FIR parse** — DONE 2026-10-02 · `docs/TODO_archive.md`

- [x] **Decision 9 needs re-deciding: FIR lines 1912/1922 exist only from 2023.** — DECIDED 2026-10-01 · `docs/TODO_archive.md`

- [x] **Strip the SYNC TEST marker before or with the next real commit.** — 2026-09-30 · `docs/TODO_archive.md`

- [x] **Proposed: a build-time continuity warning** — DONE 2026-09-29 · `docs/TODO_archive.md`

- [x] **Phase 1b — the 1998–2007 reports** — DONE 2026-09-28 · `docs/TODO_archive.md`

- [x] **The reproduction test never runs on the merge gate.** — DONE 2026-09-27 · `docs/TODO_archive.md`

- [x] **Phase 1 build (`docs/SPEC_phase1.md`).** — DONE 2026-09-27 · `docs/TODO_archive.md`

- [x] **PETER'S CALL — scope.** — DECIDED 2026-09-26 · `docs/TODO_archive.md`
- [x] **Write `docs/SPEC_phase1.md`** — 2026-09-26 · `docs/TODO_archive.md`
