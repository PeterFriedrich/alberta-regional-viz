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

### Backlog

- [ ] **T-1. Re-verify every live figure in `docs/SPIKE_regional_lens.md` and
  `docs/SCOPE_candidates.md` before building on it.** Both are dated 2026-07;
  the St. Albert service names embed the year and will have rolled; Strathcona
  publishes a new snapshot yearly. Record retrieval dates in `data/DATA.md`.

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

- [ ] **T-21. Date Calgary's three layer-dated events from a second source** (found 2026-12-25,
  after Edmonton's layer proved wrong on Sturgeon). StatCan 92F0009X (saved in
  `/home/opc/research/alberta-regional-viz/q1_boundary_audit_2026-10-03/changes/`):
  - 2011 withdrawal (O.C. 43/2011): change 480001 dates a Calgary-to-Foothills annexation
    2011-01-01. The year is right; the event could carry the day.
  - 2023 annexation (O.C. 364/2021, 4.28 km²) and withdrawal (O.C. 210/2023): no Calgary
    annexation is listed in the 2016–2025 issues, so the year rests on the city layer alone
    (A22). Needs the Orders.

- [ ] **T-15. Merge gate deps.** `requirements-ci.txt` is pytest-only. Add
  `openpyxl`/`pandas` etc. only when a test needs them; keep it offline.
- [ ] **T-17. Recheck assumptions against council documents.** `docs/ASSUMPTIONS.md`'s
  `Council source` column names Edmonton council documents for A1, A11, A12, A13 and A15;
  all were `not_acquired` on 2026-12-05. `civic-docs-index` queued them as `wanted` that
  day (its `docs/WANTED.md`); the owner fetches them on the laptop. When each text arrives, re-test the row, update its status and `Last reviewed`.
  A15 re-tested 2026-12-06 against FCS00406's report (130904): holds; Beaumont and the OIC's Discovery Lands added to its evidence.
  A13 re-tested 2026-12-15 against `edmonton-historical-tax-rates-2026`: it covers 2022–2026 only (not the pre-2014 gap); Edmonton residential and NR agree in all five years, now `test_edmonton_rates_match_the_city_rate_table`.
  A1: 226107 (UPE01548 update, 2024-06-19) arrived 2026-12-23, and its Attachment 1 (226108) the same day. Re-tested 2026-12-23: neither says what kind of year
  the 72% and 60% are, so A1 stays SUPPORTED. The attachment's rate ratios (2010, 2022) are now a guard on A13.
  A1 again the same day, against FCS02483's tables (226115): the City's 2022 is the assessment year, and its 2024-report totals match ours to the dollar
  (`test_2024_report_matches_the_city_table_to_the_dollar`).
  A12: tested 2026-12-23 against FCS02483's real-growth estimate (226114); stays UNVERIFIED (`docs/FINDINGS_real_growth_2026-12-23.md`).
  FCS02218 Attachment 1 (236515) then showed Edmonton's existing property lost value over 2014–2023, so revaluation is part of the fall; the ring's half has no source.
  Its slides (226116) then showed the City applied Edmonton's market shift to the ring, so its estimate can't test A12; they also verified A1.
  FCS00132 (81934, 81935) read 2026-12-25: citywide growth revenue with no non-residential split, so A12 is unchanged. No A12 document is still queued.
  Next: Peter sends the requests for assessment change split into growth and market value, drafted 2026-12-23 (six municipalities, plus one asking Edmonton
  to confirm its method); text in `/home/opc/research/alberta-regional-viz/ring_growth_requests_2026-12-23/letters.txt`. NOT SENT.

- [ ] **T-22. Industrial land layer: ask ABMI first.** Peter wants the geography layer (2026-12-29); the plan
  (the newest S49 handoff, §2) isn't approved, and nothing is downloaded. Source: ABMI Human Footprint Inventory 2023
  (<https://abmi.ca/data-portal/86.html>). Its metadata §1.11 allows non-profit reproduction with credit, but proprietary
  sourced data "shall not be used or reproduced". **Request NOT SENT; Peter sends it.** Questions:
  1. May a free public map show simplified industrial polygons with credit, and may the clipped file sit in a public repo?
  2. Which records are proprietary, and are any in the Industrial Sites sublayer (08)?
  3. How are warehouses, logistics parks and retail classed?
  4. Can releases from different years be compared for change over time?

  Contact printed in the 2023 metadata: `abmiinfo@ualberta.ca`; check it against ABMI's contact page before sending.
  Evidence: `abmi_licence_2026-12-29/` in the research folder. The `data-issues` session will file the request and send
  its ID; add it here.

## Done

Closed items moved out of `## Open work` live in **`docs/TODO_archive.md`** — one line each below, reasoning there.

- [x] **T-20. Phase 4 build: the v1 map app** — DONE 2026-12-25 · `docs/TODO_archive.md`

- [x] **T-19. Phase 3 build: boundaries and events** — DONE 2026-12-22 · `docs/TODO_archive.md`

- [x] **T-2. Phase 3 gate: verify the brief's history from primary sources before any of it reaches an output.** — 2026-09-26 · `docs/TODO_archive.md`

- [x] **T-18. Add a licence to the repo.** — DONE 2026-12-05 · `docs/TODO_archive.md`

- [x] **T-9. Caption the NR+linear rise across the 2007–2009 gap.** — DONE 2026-12-05 · `docs/TODO_archive.md`
- [x] **T-16. Caption the region definition on every share chart.** — DONE 2026-12-05 · `docs/TODO_archive.md`

- [x] **T-14. Phase 4 architecture pass: propose "no runtime third-party dependency"** — DONE 2026-12-05 · `docs/TODO_archive.md`

- [x] **T-13. Population 1997–2000.** — DONE 2026-12-05 · `docs/TODO_archive.md`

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
