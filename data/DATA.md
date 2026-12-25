# Data Sources

Reference for raw input files. Update this file when you discover column name
quirks, encoding issues, or anything unexpected. Do not rely on memory — write it
down here. A defect in the *publisher's* data goes in `docs/DATA_ISSUES.md`,
with a status saying whether they have been told.

**Download completeness:** an API that pages or caps truncates *silently* — it
returns exactly that many rows with no error. ArcGIS REST caps at
`maxRecordCount` per call (paginate with `resultOffset` + `orderByFields`);
every downloader verifies its row count against the live
`returnCountOnly=true` count and fails hard on a mismatch.

**Vintage:** record, per source, the dataset id, the retrieval timestamp and
the publisher's own last-updated stamp. A guard must measure the DATA (row
counts, max date in the file), never a metadata string that can go stale
while the guard stays green.

⚠️ Unless a section says it was fetched into this repo (the equalized PDFs, the
FIR workbooks), it was verified in the Edmonton repo on the dates shown and
**has not been re-fetched since**.

## Sources

### St. Albert — LandScape property info (ArcGIS Online)
- **Publisher / URL:** City of St. Albert, ArcGIS Online org `fyyY0cNXvmUWvX1x`;
  `https://services1.arcgis.com/fyyY0cNXvmUWvX1x/arcgis/rest/services/LandscapePropertyInfo2026/FeatureServer/0`
  (prior year: `LandscapeTaxAssessment2025_view`). The on-prem `gis.stalbert.ca` server is decommissioned (301).
- **Licence: UNRESOLVED** — not catalogued on `data.stalbert.ca`; no `licenseInfo` on the item. **Do not bulk-pull or commit per-parcel rows.** Server-side `outStatistics` aggregates are the permitted fallback pending the City's answer.
- **Verified:** 2026-07-17 — **not since**
- **Rows / columns:** 29,366 (2026); `Roll_Number`, `Neighbourhood`, `Property_Class`, `Assessment_Class` (code), `Assessment_Description`, `LotSize_sqm`, `Assessment_Year`, `Assessed_Value`, `CurrentTaxLevy`, `Year_Built`, `Shape__Area`. `maxRecordCount` 2000.
- **CRS:** wkid 102187 / **EPSG:3776** (NAD83 / Alberta 3TM 114°W) — reproject to EPSG:3400 on ingest.
- **Quirks:** `CurrentTaxLevy` is the TOTAL bill (municipal + education + Heartland) — validated by rate arithmetic (res ≈ 11.08/$1000, non-res 17.587/$1000); back the education share out for municipal-only comparisons. Exempt classes carry value with levy = 0 (a real zero). Service name embeds the year — expect it to roll.

### Strathcona County — property tax assessment (ArcGIS Hub, annual)
- **Publisher / URL:** Strathcona County Open Data, org `B7ZrK1Hv4P1dsm9R`, hub `opendata-strathconacounty.hub.arcgis.com`; one service per tax year 2012–2026 (2016 absent). 2026: item `211214c329394005a5a3c43a277b0d38`, layer `.../services/2026%20Property%20Tax%20Assessment/FeatureServer/0`.
- **Licence:** Open Government Licence – Alberta (catalogued; attribution required).
- **Verified:** 2026-07-17 — **not since**
- **Rows / columns:** 43,365 (2026); `roll`, `address`, `bldg` (dwelling type), `assess_2025` (field name embeds the valuation year), `parcelarea` + `measured_in` ("Acres" / "Sq. Mete" / "Units"), `latitude`/`longitude`. `maxRecordCount` 1000. **No class field, no levy.**
- **CRS:** point geometry, lat/lon — every vintage checked. No polygons; lot area is an attribute.
- **Quirks:** residential-improved only — the county's heavy-industrial base is absent. ⚠️ **Whole-building value repeated on every unit record** for some complexes (6101 Eton Blvd: 259 rows × $70.7 M) but not others; naive sum $116.8 B, strict dedup $21.3 B; dedup rule unsolved. Mill rates: municipal res 4.5822 / non-res 10.9933 per $1000 (2026 bylaw); history table at `strathcona.ca/.../tax-rates/` is server-rendered, plain scrape works.

### Alberta Municipal Affairs — equalized assessment report (PDF series)
- **Publisher / URL:** open.alberta.ca publication `2368-657x` (list the resources via CKAN `package_show?id=2368-657x`). One PDF per report year, 2009–2026.
- **Licence:** OGL-Alberta.
- **Verified:** 2026-09-26 (spike: `docs/SCOPE_candidates.md` §"Spike").
- **Columns:** Municipality Type, Municipality, Residential, Farmland, Non Residential (Non regulated), NR Linear Property, NR Railway (present through the 2019 report, absent from 2020, when it moved into NR Linear Property: railway-heavy members' linear rises by about their old railway amount, e.g. Banff 16.9M → 36.9M; measured 2026-11-20), NR Co-generating M&E, Machinery and Equipment, Grand Total. Type subtotal rows are unlabelled.
- **Quirks:**
  - **2009 and 2010 are scanned images with no text layer.** 2011+ extract with `pypdf`.
  - Names are mixed case up to about 2019 and upper case after. Old names differ: "Foothills No. 31, M.D. Of" (→ FOOTHILLS COUNTY); Rocky View is "Rocky View County" as early as 2011.
  - 2012–2016 layouts defeated a single-line regex for Beaumont and Devon.
  - **Year mapping: taxation year = report year − 1** (Municipal Affairs, *Guide to Equalized Assessment in Alberta* §5, `municipalaffairs.alberta.ca/documents/as/guide_to_equalized_assessment.pdf`, checked 2026-09-27). Reports are dated Oct/Nov of the prior year.
  - **2012–2016 print zero as a blank cell.** Rows have fewer numbers than columns, so place values by x-position (numbers are right-aligned per column), never by order.
  - **Older series:** publication `1844032` covers reports 1998–2008. Its resources are named "YYYY equalized assessment report", without the "Provincial" prefix. Reports 1998–2007 have a text layer; **2008 is image-only.** Parsed 2026-09-28 (`docs/SPEC_phase1.md` §"Phase 1b (built 2026-09-28)").
    - **Reports 2005–2007** use the 2011+ 8-column layout.
    - **Reports 1998–2004 layout:** 4 classes plus Grand Total: Residential (incl. farmland) / Non Residential / Machinery & Equipment / Linear. M&E prints *left* of Linear.
    - **Railway sits inside Non Residential in 1998–2004.** The evidence is I.D. No. 12 Jasper Park in 2004 vs 2005. **Co-generating M&E** has no column in these years.
    - **Section headings in the name column:** 1998–2004 print headings ("CITIES", 2001's "Rural Municipalities") where names go. 1999 and 2000 wrap long names *above* their values ("Regional Municipality of Wood" / "Buffalo 941,…"), and wrap subtotal labels around them ("TOTAL SPECIALIZED" / values / "MUNICIPALITIES").
    - **Uncovered rows:** Special Areas and Redwood Meadows sit outside every subtotal (first in 1998, last in 2002–2004). Only the grand total covers them.
    - **One-off quirks:**
      - 1998–1999 print zero as `-`, which sits about 10 pt left of the column's right edge.
      - 1999 splits the total's first digit into its own word (`7` + `32,059,142`).
      - 2004 prints Strathcona County's row without thousands separators.
      - One page of the 2000 report is shifted about 7 pt, and two 1998 rows by 3 pt; the parser anchors each row on its own total.
      - Some reports have a by-type summary page (1999 p11, 2000 p10) that is skipped.
        These pages tie to the parsed rows by class, to the dollar (audited 2026-09-28).
      - **"Capped" before 2000:** the 2000 report's history table marks the 1997–1999 totals "capped" and 2000 "uncapped" (+18.25%), and its preface says "the 2000 equalized assessment is not capped". **Measured 2026-11-20:** taxation 1997–1998 are on a different footing. Across the boundary each core's NR grew about twice its ring's or more (Edmonton +19.7% vs +9.0%, Calgary +44.0% vs +15.9%), and FIR's EA for those years is capped too. From 2000 the report is uncapped, and the 2000 requisition averaging and caps (5% residential, 10% NR) sit in a separate variance regulation. The pre-2000 rule itself is unsourced (`docs/FINDINGS_equalization_basis_2026-11-20.md`). **Handling (2026-11-25):** the rows stay in `core_ring_share.csv`, marked "capped" in `basis_note`; the headline starts at taxation 1999.
    - **Names:** 1998 uses "City of Edmonton", "M.D. of Rocky View No. 44" and similar. 2001–2004 print "Airdire", and 2001 prints "Foothills No. 32" for No. 31. The 1998 report has a second Calgary row, "City of Calgary (Part II)", with no explanation in the report.
    - **Publisher rounding** (`docs/DATA_ISSUES.md`):
      - In 1999, six subtotals are off by 1–5 in the residential and grand-total columns.
      - In 2006, two row totals are off by 1 (Bassano, Swan Hills).
  - Each row's classes sum to its Grand Total. Use that as the parse check.
  - Dissolutions are noted in the page header (e.g., Hythe → County of Grande Prairie, 2022).

### Alberta Municipal Affairs — FIR workbooks, tax rates, equalized assessment
- **Publisher / URL:** `open.alberta.ca/opendata/municipal-financial-and-statistical-data` (FIR/SIR yearly workbooks 2003–2025, zips to 1994; `2026_Tax_Rates.xlsx`), `open.alberta.ca/dataset/equalized-assessment-report` (XLSX 2024–2026).
- **Licence:** OGL-Alberta.
- **Verified:** FIR workbooks fetched and fingerprinted here 2026-10-01 (below); tax-rates and equalized XLSX not since 2026-07-18.
- **Rows / columns:** one row per municipality-year; Schedule MR: `MR(1)` municipal levy, `MR(2)` taxable assessment by class, `MR(3)` mill rates; 51 sheets per workbook.
- **Quirks:** cross-municipality assessment *levels* need the equalized report. Raw FIR assessment is annual market value, but municipal assessment levels and bases differ, and equalized = taxable ÷ assessment level (corrected 2026-09-26: the old wording blamed missing revaluation, which is wrong). Within-year shares only with care.
- **Transfers** (per the 2024 FIR Manual, p. 11, checked 2026-09-26): line 1902 federal capital, **1912 provincial operating**, **1922 provincial capital**, 1931/1932 local government operating/capital. Revenue is recognized under PS 3410, not as cash allocated. Class buckets are not 1:1 with municipal tax classes (an "Other" bucket). Manual, reviewed input: re-fetch annually, eyeball the diff, commit.

#### Fetched into this repo (2026-10-01): `src/fetch_fir.py` → `src/fingerprint_fir.py`
- **Package:** CKAN `package_show?id=municipal-financial-and-statistical-data`.
  The slug and the id `cde4c4fd-a0b2-4816-af43-13de7a3fd3e3` resolve to the same
  package. It has 13 resources: workbooks for 2017–2025, a `2026_Tax_Rates.xlsx`,
  and three era zips (2009–2016, 2003–2008, 1994–2002). **Coverage is financial
  years 1994–2025**, with no gap. The publisher re-stamped the 2022–2025
  workbooks in July–September 2026, so expect restatements.
- **Raw files** go to `data/raw/fir/` (not committed), with a `manifest.json`
  (sha256, retrieval time, publisher `last_modified`). **The committed
  fingerprint is `data/fir_schema.json`.** It records every sheet of every file:
  title, header row, item-code row, municipality-row count, and the YEAR values
  in the rows. `tests/test_fir_schema.py` pins the facts below against it.
- **Four layouts:**
  - **2009+:** one workbook per year, one sheet per schedule (`D(1)-Total`,
    `EA(1)-Assessment`, `POPL(1)-Population`, …).
  - **1994–2000 and 2004–2008:** one `.xlsx` per schedule, `YYYY/YYYY-<schedule>.xlsx`.
  - **2001:** legacy `_colN.XLS` files with **no item-code row**.
  - **2002 and 2003:** legacy `.xls` in sub-folders. `2003-EA-MR/` ships in
    *both* era zips, byte-identical (checked).
- **Every sheet:** row 2 (the YEAR row) is the header, and the next row holds
  5-digit item codes (`01920`). Municipality rows carry a 4-digit `CODE`
  (Edmonton `0098`, Calgary `0046`). The codes are in `data/regions.csv` → `fir_code`.
- ⚠️ **Lines 1912/1922 exist only from 2023.** From 1994 to 2022 the provincial
  transfer lines are **01910 "Unconditional" / 01920 "Conditional"**, which is a
  different cut from operating/capital. The two can't be spliced. Decision 9
  is amended (2026-10-01): the headline is the total of the two lines.
- ⚠️ **MR(2) taxable assessment by class exists only from 2023** (sheet
  `MR(2)-Assessment`). 2009–2022 have no MR(2). 1998–2008 have per-class `MR-*`
  files. Their columns 08200–08240 look like assessment, but this is unverified.
- **EA (equalized assessment) is published in FIR for 1997–2025**, with
  columns for Linear, M&E, Non-Residential, Railway and Co-gen M&E subtotals.
  This is the same metric as the Phase 1 PDFs, published a second time. It is
  not an independent valuation, but it can catch parse slips and print typos.
  2001's `EQASSMT 2001.XLS` has no railway column, and its title says "figures
  downloaded as of November 2002 and can change".
- **The `2001/` folder holds some 2002 data.** `EQASSMT 2002.XLS` and both
  `Mr_col*.XLS` files carry YEAR 2002 in their rows. A parser must use the
  row's YEAR, not the folder name.
- **FIR has no "City of Calgary (Part II)" row.** Code 0046 is "CALGARY" in
  every year. Compare this with the PDF alias in `regions.csv`.
- **Unreadable files:** `sir Form.xls` (2003) and the root-level
  `Statistical_Return.xls` are encrypted. Together with `Financial_*.xls`, they
  look like blank return forms, not data. They are recorded in the fingerprint
  as `unreadable`.

#### Parsed (2026-10-02): `src/parse_fir.py` → `data/processed/fir_long.csv`
- **Year mapping: FIR financial year Y = equalized REPORT year Y** (taxation
  year Y−1). Member-level NR/linear/M&E match the parsed PDFs exactly on 1,048
  of 1,532 values at that offset, and on ≤ 12 one year either side
  (`test_fir_year_is_the_equalized_report_year`).
- **FIR vs PDF, same report year:** 68% exact, 89% within 1%, 98% within 5%.
  Where they differ, FIR is usually *lower* (402 lower vs 82 higher).
  **Cause (2026-10-17): FIR's EA is a later vintage, revised for assessment
  changes municipalities reported after the original report.** It is not a
  different inclusion rule. The evidence:
  - The province's **"Updated equalized assessment"** report (open.alberta.ca
    package `c41ae976-…`, published for 2024–2026 only) states that it reflects
    "assessment changes … reported by municipalities to the province up to
    February 28" of the next year. Its footnote ties report year 2024 to "the
    2022 assessment year". Alberta taxes that in 2023, which supports
    `taxation_year = report_year − 1`.
  - For report year 2025 it equals FIR on 101 of 104 member-class values; the
    PDF equals FIR on 81 of 104.
  - FIR 2024 matches neither exactly, so FIR is a database extract taken at
    FIR publication time, not a copy of either report.
  - The differences sit in the market classes, which are the ones appealed:
    NR and residential differ on about half of member-years. Province-assessed
    linear, M&E and railway mostly match.
  - Edmonton and Calgary NR and residential never match, in any year.
  - Reductions dominate, and they peak in the 2016 downturn year (Edmonton NR
    −$2.04B, −4.9%).

  **Effect on the core share** (FIR-built minus committed, Calgary 2001 excluded):
  - From 2005: Calgary within 0.28 pp. Edmonton's median is about −0.08 pp,
    with −0.84 pp (`nr`) in 2016 and +0.70 pp (`nr_all`) in 2024.
  - 2000–2003: Edmonton up to −1.5 pp.

  The research folder is `/home/opc/research/alberta-regional-viz/fir_pdf_gap_2026-10-17/`.
- **FIR covers report years 2008–2010**, which is the scanned-PDF gap that holds
  Edmonton's 72% anchor year. **It fills that gap from 2026-10-19**
  (`docs/SPEC_phase1.md` §"Phase 1c"). The rows carry `source = fir_ea`.
- **The four kept-as-printed anomalies:** in each case FIR's row adds up to its
  own total and sits within 25% of its neighbours' midpoint. The printed value
  is ≥ 40% off. Airdrie 2017 is the clearest: the PDF total omits NR, while
  FIR's total includes 1,548M. Devon 1999 differs in NR, linear *and* M&E, but
  its residential matches. See `test_fir_resolves_the_four_kept_as_printed_anomalies`.
  **Corrected 2026-10-02**, six cells, in `data/corrections.csv`. FIR 2001's NR
  column includes railway: it matches the PDF's NR-incl-railway exactly for 14 of 21
  members.
- **FIR's own error: Calgary 2001 NR = 1,622.9M** in the legacy `EQASSMT 2001.XLS`
  (PDF: 16,560M). FIR's components fall 14.6B short of its own grand total. It
  is the only EA row in FIR that doesn't add up (`test_fir_ea_rows_add_up_except_calgary_2001`).
- **No POPL sheet in the 2020–2022 workbooks** (`parse_fir.POPL_ABSENT`).
- **Electric (-E) and gas (-G) supplements** reuse Schedule D's title in the
  per-schedule eras (1994–2000, 2004–08). They are excluded by file name.
- **The 2002 copy in `2001/` is not read.** `2002/EA/` is the year's own file;
  the `2001/` copy is an earlier download whose title says "can change".
- **Blank ≠ 0:** 640 member-line values are empty cells (mostly co-gen M&E and
  railway). They are written empty, not as 0.

#### Schedule MR, tax rates (parsed 2026-11-26): same module → `fir_long.csv` (Phase 2c)
- **Schedules:** `MR_NR` / `MR_RES` 1998–2008 (one sheet per class group; the municipal rate is item 05800 in each); `MR_RATE` (mill rate) 2009–2026, `MR_LEVY` 2017–2026 (**blank for every member 2017–2022**; values from 2023), `MR_ASSESS` 2023–2026, one column per class: 10030 residential, 10032 farmland, 10034 non-residential **including linear**, 10036 NR small business, 10038 M&E (**blank for every member 2009–2022**; Edmonton's is 0 from 2023), 10040 other. 2026 is read from the package's `2026_Tax_Rates.xlsx`, which carries the newest year ahead of its financial-year workbook.
- **Units:** mills ($ per $1,000). Municipal and education rates sit side by side; only the municipal general rates are read.
- **No 2001:** the 2001 folder's `Mr_col1/2.XLS` hold 2002's rows, in $ per $1 of assessment, under the title "Tax Rate Information". They are not read.
- **Absorbed municipalities** (decision 8) have their own MR rows under the member's `muni_id`, distinguished by `fir_code`. A member's rate is its OWN code's row; never sum rates.
- **"Other" (10040) is not one class.** For Edmonton it holds Other Residential, i.e. apartments (per `edmonton-tax-viz`, from the implied rate); elsewhere it can hold annexed, vacant or total-minimum-tax rows. Edmonton's legacy annexed properties, taxed at Leduc County's rates under OIC 359/2018, probably sit here (unchecked).
- **Small business (10036) is a misfiling, not a class, in every member-year seen.** Only Beaumont (2025–2026) has a base there: most of its NR, at the same rate as 10034, while its bylaw has one NR class. Devon's 10036 rate (2025–2026) sits on a zero base and equals its residential rate. `build_tax_rates.py` adds the 10036 base to `nr` at its own rate from 2025 (DATA_ISSUES 2026-11-29).
- **A residential sub-class can be blended in, left out, or filed under "Other".** Spruce Grove levies a higher multi-family rate (about 9.1–9.4 mills against 6.4–6.7, on 4–5% of residential). For 2024–2026, MR's 10030 base is the bylaw's main plus multi-family bases and its rate is their levy-weighted blend, exact against each bylaw. In 2023, MR prints the main rate and files multi-family under 10040. In 2021–2022, MR prints the main rate. Through 2024 the pool weights the EA residential base, which includes multi-family, so the main-rate years understate Spruce Grove's rate by about 0.11–0.12 mills and the Edmonton ring's by about 0.01. Spruce Grove's own series steps about 0.12 mills at 2024 partly from this. Not fixed. Years before 2021 are not checked.
- **Levy at bylaw time,** not collections: supplementary tax is not in MR(1).
- **Checked:** MR(1) = MR(2) × MR(3) ÷ 1000 for every member, class and year 2023–2026 (`test_mr_levy_is_rate_times_assessment`). Edmonton matches `pwis-wc4c` (2016, 2024, 2025) and the City's 2026 rates exactly. Every member-year's NR rate matches the Regional Dashboard except the explained and logged sets (`test_fir_nr_rate_matches_the_regional_dashboard`; next section).

#### Transfers per capita (built 2026-10-02): `src/build_transfers.py` → `data/processed/transfers_per_capita.csv`
Committed, 625 rows: 21 members plus core and ring for each region, × 2001–2025.
Columns: `region, level (member|side), unit, role, year, transfers, population,
per_capita, per_capita_5yr, basis_note`. Nominal dollars.
- **Absorbed villages:** `fir_long.csv` files Blackie (0032), Entwistle (0104),
  New Sarepta (0234) and Wabamun (0364) under the absorbing member's `muni_id`,
  with their own `fir_code`. Their Schedule D rows end in 1997, 2000, 2009 and
  2020. EA keeps all-zero placeholder rows for Blackie and Entwistle until 2004.
  New Sarepta and Wabamun print their names in capitals in some eras.
- **Negative line:** Spruce Grove 2015 conditional transfers are −$1,760,210, after
  $20.1M in 2014. This looks like a reversal of grant revenue recognised the year
  before. It is kept as printed and named in `basis_note` (member and ring rows).
- **No blank transfer values** in any member-year.

#### Tax rates (built 2026-11-26): `src/build_tax_rates.py` → `data/processed/tax_rates.csv`
- **Columns:** `region, level, unit, role, taxation_year, class, mill_rate, weight, weight_basis, n_codes, basis_note`. Mills, municipal only. Spec: `docs/SPEC_phase1.md` §"Phase 2c". Committed for the merge gate.
- **Shape:** 1,512 rows: 21 members + 2 sides + region per region, classes `nr` and `residential`, 1998–2026 without 2001.
- **Quirk:** `weight_basis` is `equalized` through 2024 and `taxable` for 2025–2026; a pooled rate can step by up to ~0.13 mills at the switch.
- **Quirk:** Foothills 2024 does not use FIR Schedule MR (its levy is 1.56× / 1.99× what Schedule K(1) "Property Taxes" says was levied): NR = Regional Dashboard, residential = K(1) levy ÷ MR assessment (`RATE_FIX`; `docs/DATA_ISSUES.md` 2026-11-26). K(1) is parsed into `fir_long.csv` as `K1_TAX` (next bullet).
- **Quirk:** Chestermere 2018 (residential, NR) and 2020 (NR) take the tax rate bylaws' general municipal rates, not MR's (`RATE_FIX`; `docs/DATA_ISSUES.md` 2026-11-28): 2020 MR prints the vacant-land sub-class rate.
- **Quirk:** Morinville 2021 and Stony Plain 2023 NR take the tax rate bylaws' rates, not MR's (`RATE_FIX`; `docs/DATA_ISSUES.md` 2026-12-01): Morinville's MR rate is the vacant NR sub-class rate; Stony Plain's is in no schedule of its bylaw (general municipal + protective services = 8.4478).
- **K(1) is not a check on NR rates** (triage 2026-12-01, T-6). K(1) NR + linear taxes ÷ equalized NR base − MR rate is noisy even after removing education: through 2020 by subtracting FIR Schedule K(3) Requisition Transfers "Non-Residential" (04035, not parsed; `K(3)-Total` sheet, which also carries Railway 03970 and Farm Land 03980), which centres the year medians near 0. About 100 member-years 2009–2024 sit outside 0.55 mills. Bylaw checks found MR right and K(1) off in the persistent ones: Sturgeon 2024 (Bylaw 1658/24, 10.917 on 2,484.0M NR + 5,052.0M M&E = 82.27M levied; K(1) NR + linear + M&E 73.8M), Calgary 2017 (Bylaw 21M2017, 13.8819 on 67.77B), Cochrane 2023 (Bylaw 06 2023, 7.5315 on 695.5M; K(1) 1.4M higher), Stony Plain 2019 (Bylaw 2609/TAX/19; K(1) leaves out the 2.1-mill protective services levy). High River 2023–2024 files about 0.5M of NR under K(1) M&E; Chestermere's K(1) NR includes its sub-class levies (MR "Other", 10040). Devon's MR NR assessment (162.5M, 2023) is 24% above its equalized base. Two MR errors were found (previous bullet). The guard is a one-year spike check on member rates instead (`tests/test_build_tax_rates.py::test_no_member_rate_spikes_for_one_year`). Municipal Affairs' bylaw archive returned 404 for every pre-2016 year tried (Sturgeon 2012/2015/2018/2021, Edmonton 2013, Devon 2012, Spruce Grove 2010), so the 2009–2015 outliers are untriaged. Calgary's 1998 NR rate (18.79, against 12.94 in 1999) is the series' first year, where the spike check cannot see, and is unverified.
- **FIR Schedule K(1) "Property Taxes"** (parsed 2026-11-29 as `K1_TAX`: lines 03910, 03935, 03950, 03960, 2009–2025, members and absorbed codes, 1,480 rows; the 2009 M&E cell is blank for Cochrane, Foothills and Okotoks. A check on MR, not a published input: `tests/test_build_tax_rates.py::test_residential_rate_matches_fir_k1_levy_over_base`) (sheet `K(1)-Taxes`, 2009–2025; columns Residential 03910, Land and Improvements excl. M&E 03935, Machinery and Equipment 03950, Linear 03960): **includes the education requisition through 2020 and is municipal only from 2021**, except Edmonton, which steps at 2023 (checked 2026-11-28, every member of both regions). So K(1) ÷ base − MR rate sits at about 2–3 mills (residential) before the step and near 0 after. Rocky View 2021–2023 files about half its residential taxes under Land and Improvements. High River and Spruce Grove 2021–2022 also file part of residential elsewhere: K(1)'s total matches each bylaw's total municipal levy within 1%, but its residential column is short by about 1.4M and 3.6M (2021). Before the step, the education part is not uniform: Chestermere's 2011–2012 bylaws levy 1.58–1.59 mills of residential education against about 2.5 elsewhere, so its K(1) ÷ base sits low with MR right. (Triage 2026-11-28 against tax rate bylaws: High River 2021–2022 and Spruce Grove 2021–2022 from Municipal Affairs' `FinancialTaxRateSearch/pdf/tr_bylaws/<year>_Bylaw_<NAME>_<code>.pdf`, Chestermere 012-11 and 009-12 from the City's site.)
- **Schedule MR's rate = the bylaw's general municipal rate plus any municipality-wide special levy:** Chestermere 2011–2012 add a recreation service tax (4.914153 + 0.16487 = 5.079; 4.911902 + 0.149855 = 5.0618), Spruce Grove 2021 a Tri Leisure Centre debt levy (6.6715 + 0.0536 = 6.7251). Rates for annexed land under an annexation order (e.g. Chestermere's Schedule B) are not in MR.
#### Tax rate scenario (built 2026-11-27): `src/project_tax_rates.py` → `data/processed/tax_rate_scenario.csv`
- **A scenario, not data.** Derived from `tax_rates.csv` only. Spec: `docs/SPEC_phase1.md` §"Phase 2c scenario". Committed for the merge gate.
- **Columns:** `region, class, fit_window, year, core_share, core_rate, ring_rate, region_rate, slope_pp_per_year, basis_note`. `nr` only; 2 regions × 2 fit windows × 2026–2035 = 40 rows.

#### Spending per capita (built 2026-10-02): `src/build_spending.py` → `data/processed/spending_per_capita.csv`
Committed, 2,204 rows: 21 members plus core and ring for each region, × police,
transit and FCSS for 2001–2025, and housing for 2009–2025, less the
classification-unstable series (Calgary member and core: FCSS and housing, every year;
Edmonton member and core: FCSS 2001–2006; 96 rows, `NOT_COMPARABLE`, decided 2026-10-10). Columns: `region, level,
unit, role, function, year, gross, user_charges, net, population, gross_per_capita,
net_per_capita, excluded, basis_note`. Nominal dollars. Basis: `docs/SPEC_phase1.md`
§"Phase 2b basis" and §"The 2009 accrual switch, measured".
- **`fir_long.csv` schedules added:** `C_OP` (Schedule C Operating expenditure,
  1994–2008), `C` (Schedule C REVENUE/EXPENSE – TOTAL, 2009–2025), `E_AMORT`
  (Schedule E Annual Amortization Expense, 2009–2025) and `E_UC` (Schedule E Sales
  and User Charges, 1994–2025), for the four functions. Schedule E's sheets share
  function codes (02250 police, 02350 transit, 02440 FCSS, 02520 housing), so a
  row is identified by schedule *and* line code. 2001 is mapped by function name.
- **Pre-2009 Operating carries no amortization.** Schedule D Operating has an
  amortization line (02110), and every member reports $0 in it for 2003–2008.
- **Blank cells count as 0** here: C 6, E_AMORT 10, E_UC 58 member-lines
  (e.g. Foothills 2009 police, transit and housing).
- **Negative gross:** 12 member-function-years, all small, where 2009+
  amortization exceeds Schedule C expense (Morinville transit −$11,730 a year
  2020–24). Kept as printed and named in `basis_note`.
- **Police zeros:** Foothills to 2020; Parkland 2012–25 except 2018; Rocky View
  2012–25; Sturgeon 2001–25 except 2011; Cochrane 2022; Devon 2021.
  - **Cochrane 2022** booked police under bylaw enforcement: police $0 and bylaw
    $7.58M, against police $4.07M and bylaw $1.03M in 2021, and police $6.08M in 2023.
  - **Devon 2021** booked all protective services as "other protective" ($2.46M):
    police, fire and bylaw are all $0 that year (2020: $1.12M, $0.65M, $0.57M).
  - **Rural counties:** the Police Funding Model (from 2020) is a provincial
    requisition collected on the tax bill under "Requisitions & Other", like the
    education tax, so it is not an expense in any FIR function (Parkland County,
    https://www.parklandcounty.com/home-property-utilities/property-taxes/,
    checked 2026-10-03). Rocky View's audited statements have no police line;
    their segment note puts "fire, police and traffic enforcement" under Emergency
    Services, and the FIR bylaw line equals their Bylaw enforcement expense
    ($6,806,720 in 2021), so locally contracted policing likely sits there.
- **Calgary FCSS swings as printed:** Schedule C 01400 is $233M in 2022, $185M
  (2023), $136M (2024) and $245M (2025). Not investigated.
- **Annual reports used for the 2009 overlap** (Wayback copies, in
  `/home/opc/research/alberta-regional-viz/`): Edmonton 2009 Financial and
  Operational Annual Report (Consolidated Statement of Operations, p.37) and
  Calgary 2009 Annual Report (Consolidated Statement of Operations). edmonton.ca
  serves its reports from 2010 only. From this box it needs the certifi CA bundle.

### StatCan — CSD crosswalk (hand-built 2026-10-02): `data/csd_crosswalk.csv`
One row per member per census year (1996, 2001, 2006, 2011, 2016, 2021):
`muni_id, census_year, csd_uid, csd_name, relation, note`. Pinned by
`tests/test_csd_crosswalk.py`. Census population is published per CSD on that
census's boundaries, so a member's population is the sum of its rows that year.
- **Sources (StatCan Open Licence):**
  - SGC structure lists 2011, 2016, 2021 (`statcan.gc.ca/en/subjects/standard/sgc/<year>/index`).
    Every 2011–2021 code and name in the file was matched against them, with no mismatches.
  - SGC concordances 1996→2001 (`sgc/2006/sgc01sgc96`), 2001→2006 (`sgc/2006/2001-2006`),
    2006→2011 (`sgc/2011/concordances-2006-2011-1`), 2011→2016 (`sgc/2016/concordance-2011-2016`).
    They list only changed CSDs, so a code absent from them is unchanged.
  - Interim List of Changes to Municipal Boundaries, Status and Names (92F0009X),
    2019–2024 issues, for 2016→2021. StatCan's 2016→2021 concordance page returned 500.
- **Every member's code is constant 1996–2021.** Only names and types change; renames
  are in `note`.
- **`relation = absorbed`**: four dissolved villages, merged into a member by
  decision 8, listed until their last census as their own CSD:
  Blackie → Foothills (gone by SGC 2001), Entwistle → Parkland County (gone by
  SGC 2001), New Sarepta → Leduc County (gone by SGC 2011), Wabamun → Parkland
  County (2021-01-01, 92F0009X 2021). They were found by listing every
  municipality that stops appearing in `equalized_long.csv`, then checked
  against the concordances. Edmonton Beach (1998–99 reports) was renamed
  Spring Lake, which is not a member.
- **Not included:** First Nations reserves inside or next to members (e.g.
  Wabamun 133A/B, Stony Plain 135, Tsuu T'ina 145). They are separate CSDs, are not
  municipalities, and have no FIR or equalized rows.
- **Boundaries are as of each census.** Annexations between members, or from
  non-members, are not adjusted. This is the same basis as the equalized assessment.
- **No CSD type column:** the SGC structure lists carry no type. Type changes
  (Beaumont, Chestermere to city; Leduc and Parkland County CM to MD) are in `note`.

### StatCan — population estimates, table 17-10-0155 (fetched 2026-10-02): `src/fetch_population.py` → `data/processed/population.csv`
July 1 estimates by CSD on **2021 boundaries**, 2001–2025, release 2026-01-14
(StatCan Open Licence). Decision 2026-10-02. The output is committed, 525 rows:
`muni_id, region, role, year, population, population_asof, estimate_status, csd_uid, release`.
`population` is the table's value, on 2021 boundaries. `population_asof` is the same
value on that year's boundaries (below), and it is what the per-capita builds divide by.
- **Source:** the full-table CSV `www150.statcan.gc.ca/n1/tbl/csv/17100155-eng.zip`.
  `releaseTime` and the footnotes come from WDS `getCubeMetadata`. The raw zip and
  `manifest.json` (sha256) are in `data/raw/population/` (gitignored).
- **Join:** the last 7 digits of `DGUID` (`2021A0005` + CSD code) against the
  2021 member rows of `data/csd_crosswalk.csv`. Absorbed villages need no rows here:
  on 2021 boundaries they are already inside their member.
- **Estimate status** is parsed from the table footnote: final intercensal
  2001–2020, final postcensal 2021, updated postcensal 2022–2024, preliminary
  2025. A release that rewords the footnote fails the fetch.
- **The estimates are 0–6% above the 2021 census counts** (98-10-0002), because they
  correct for undercoverage. Edmonton +4.0%, Fort Saskatchewan +5.5%,
  Parkland +2.9%. Never mix them with census counts in one series.
- **Annexations are back-cast** to 2021 boundaries, unlike the equalized
  assessment, which uses each year's boundaries.
  - **`population_asof` undoes this** (decided 2026-10-03), using
    `data/annexations.csv`. That file has these columns:
    `effective, gainer, loser, people, change_list`.
    - `gainer`/`loser` are member `muni_id`s or lower-case names of non-member
      neighbours.
    - `people` is the census count of the transferred area at the census before
      the change.
    - `change_list` is the 92F0009X list that carries the event, which is also
      its census window. It's needed because two changes effective 2006-01-01
      fall in different windows.
    - Guarded by `test_annexations_reproduce_the_census_adjusted_counts`.
  - Audit Q1 (2026-10-03) listed every annexation 2001–2025 that moved people and
    involves a member: 29 events from StatCan 92F0009X, which match the census
    adjusted counts. Event table and errors:
    `docs/FINDINGS_per_capita_boundaries_2026-10-03.md`.
  - Before `population_asof`, against FIR's as-of-year dollars, the per-capita error reached 8.2% in member rows
    (Chestermere 2001) and 2.6% in Calgary's police ring (2001). Edmonton's core and
    ring stayed within 0.21%.
  - 92F0009X change codes 8/9 and 10/11 are StatCan map or population corrections, not
    annexations. Chestermere's +442 in 2001 is one.
  - Comparing 17-10-0142 with 0155 isolates boundary moves only in census years:
    intercensal years carry revisions between the two vintages, e.g. Calgary +667 in
    2001 with no annexation.
- Replaces the inactive 17-10-0142 (2016 boundaries).
- **1997–2000 are modelled, not estimated** (T-13, decided 2026-12-05; no StatCan
  CSD estimates exist before 2001). `src/backcast_population.py` appends 84 rows;
  `fetch_population.py` calls it before writing, so a re-fetch keeps them.
  `population_asof` = the member's share of its census division, geometric
  between the 1996 and 2001 census counts (census day is mid-May; the shares are
  used as July 1 values, as in the back-test), × the division's July 1 estimate
  (17-10-0039, ×17-10-0152/17-10-0039 at 2001 to splice). `population` adds
  2001's gap between the two columns, which puts it on 2021 boundaries like every
  other year (no annexation in `data/annexations.csv` took effect before 2002).
  The splice ratio is 1.0016 in both divisions; it mixes the vintage revision with
  any 2001→2021 change to the divisions' outer boundaries, which is unchecked. `estimate_status`
  starts `modelled: CD share`; `release` is `17-10-0039 (archived); 2001 Census`.
  - Inputs, committed: `data/census_2001_csd.csv` (per member: 2001 count, 1996
    count on 2001 boundaries, the census's boundary-adjusted flag, census division;
    plus CD 6 and CD 11 rows; from the 2001 census tables, Wayback copies) and
    `data/cd_estimates.csv` (CD 6 and 11, 17-10-0039 for 1996–2001 and 17-10-0152
    for 2001). CD 11's census count excludes incompletely enumerated reserves (†)
    while its estimate does not, so Edmonton members' shares run high by the reserves'
    part of the division (bounded at 2001 by the seam below; `docs/ASSUMPTIONS.md` A20).
    Extraction script and sources: `research/alberta-regional-viz/t13_population_1997_2000_2026-12-04/`.
  - **Six members' 1997–2000 rows are on 2001 boundaries**, not each year's:
    the 2001 census adjusted their 1996 counts (Beaumont, Leduc, Leduc County,
    Parkland, Foothills, Okotoks) and the originals are unreachable (www12 403).
    Side totals rest on `docs/ASSUMPTIONS.md` A19.
  - **Chestermere and Rocky View are flagged too**: the 2001 census counts the
    442-person map correction in Rocky View, the estimates in Chestermere, so the
    model's 2001 is 12.9% under the estimate for Chestermere and 1.3% over for Rocky View.
  - Seam at 2001 (model run at 2001 against the estimate): every side within
    0.34% and every unflagged member within 0.6% as built; the test's bars are
    0.5% and 1% (`tests/test_backcast_population.py`).
    The back-test on 2006–16 is in `docs/ASSUMPTIONS.md` A20.

### StatCan — CPI, table 18-10-0005-01 (fetched 2026-12-04): `src/fetch_cpi.py` → `data/processed/cpi_alberta.csv`
Annual average CPI, not seasonally adjusted, release 2026-01-19 (StatCan Open
Licence). Decision 2026-12-04 (TODO T-12). The output is committed, 32 rows, 1994–2025:
`year, cpi_2002_100, to_2025_dollars, release, basis_note`.
- **Series:** Alberta, all-items, 2002=100, vector `v41694625`. The fetch fails if that
  vector stops being this geography, product or unit, or if any year from 1994 (the
  first FIR transfers year) to 2025 is missing.
- **Use:** outputs stay nominal. A chart multiplies a year's dollars by
  `to_2025_dollars` (CPI 2025 ÷ CPI that year). FIR transfers and spending use their
  own year, since municipal fiscal years are calendar years. Equalized assessment for
  taxation year T uses T−1's factor, because it is valued at July 1 of the year
  before (`docs/ASSUMPTIONS.md` A16).
- **Not for pooled columns:** `per_capita_5yr` in `transfers_per_capita.csv` pools five
  years of nominal dollars, so no single year's factor deflates it. A chart rebuilds it
  from deflated yearly `transfers` ÷ `population`.
- **Range:** the table stops at 2025 even after StatCan publishes 2026; a later year
  joins only when `BASE_YEAR` is moved on purpose.
- **Checked:** the table covers every year of `transfers_per_capita.csv`,
  `spending_per_capita.csv` and `core_ring_share.csv` (taxation year − 1)
  (`test_cpi_covers_every_dollar_output_year`).

### Alberta Regional Dashboard — non-residential mill rates (fetched 2026-11-26): `src/fetch_dashboard_rates.py` → `data/processed/dashboard_nr_rates.csv`
- **Publisher / URL:** open.alberta.ca "Non-residential mill rates by municipality" (`c8a1e097-0081-4249-babb-164d3e709c0b`); the CSV is served from `https://regionaldashboard.alberta.ca/export/opendata/Municipal%20Tax%20Rates/csvs`. Its CKAN resource dates say 2017, but the data runs to the current year.
- **Licence:** OGL-Alberta.
- **Shape:** 9,534 rows, 331 CSDs, 1998–2026, one row per CSD and year: `CSDUID, CSD, Period, IndicatorSummaryDescription, Tax Rate Type, UnitOfMeasure, OriginalValue`. **Non-residential only, municipal only.** 2026 is partial province-wide (313 CSDs) but complete for our 21 members.
- **Use:** a check on FIR Schedule MR, never a source for a published number. **Not fully independent:** it repeats MR's wrong Chestermere 2018 and 2020 NR rates (`docs/DATA_ISSUES.md` 2026-11-28), though not Foothills 2024's. Joined through `data/csd_crosswalk.csv` (2021 rows). Raw file and manifest (sha256, retrieval time) in `data/raw/dashboard/`, not committed; the member extract is committed for the merge gate.
- **Quirk (defect, `docs/DATA_ISSUES.md`):** a CSD that absorbed municipalities carries the **sum** of their mill rates for the years before the merger: Leduc County + New Sarepta to 2010, Parkland + Entwistle + Wabamun to 2020 (e.g. Parkland 1998: 8.353 + 33.152 + 12.000 = 53.505).
- **Has 2001,** which FIR lacks. Its 2001 values differ from its 2002 values for 20 of 21 members, so they are not the mislabelled 2002 file. Their source is unknown.

### Boundaries, Phase 3 (fetched 2026-12-06): `src/fetch_boundaries.py` → `data/raw/boundaries/` (not committed)

- **2025 member polygons:** Government of Alberta map service
  `geospatial.alberta.ca/titan/rest/services/boundaries/`, OGL-Alberta, EPSG:3400.
  Cities `municipal_communities_public` layer 5 (`CITY_CODE`), towns layer 3
  (`TOWN_CODE`), Strathcona `municipal_boundary_public` layer 1 (`SPMUN_CODE`),
  counties layer 3 (`MD_CODE`). Each `regions.csv` `fir_code` matches one polygon
  (guarded by `tests/test_fetch_boundaries.py`).
- **County polygons have no holes.** A county's polygon encloses every town,
  village, summer village and First Nations reserve inside it: Airdrie, Chestermere,
  Cochrane and Tsuut'ina 145 (296 km²) inside Rocky View; Spruce Grove, Stony Plain,
  Enoch 135 and Paul's Wabamun 133A/B inside Parkland; Alexander 134 inside Sturgeon.
  The fetch also pulls those layers (cities, towns, villages, summer villages,
  `federal_indian_reserve` layer 0) within the counties' bounding box, for the build
  to subtract. Hamlets, urban service areas (Sherwood Park) and the "Settlement"
  layer (the historic river-lot surveys) belong to their county and are not
  subtracted.
- **Edmonton annexation history:** `data.edmonton.ca` c2wd-nyfn (Socrata;
  `annex_date`, `annex_id`, `annex_description`, `area_km2`), Open Government
  Licence – City of Edmonton v1.0. 36 rows since 1892; no pieces overlap; the three
  "Separation" rows (9A, 10B, 10C) lie inside the city when they take effect, and
  row 19 (1959) re-annexes them. Replayed in date order (add annexations, subtract
  separations) the union is 768.67 km², against 782.06 for the GoA polygon:
  **the layer leaves out the North Saskatchewan River bed** (one 12.56 km² strip,
  about 200 m wide and 63 km long, which splits the union into separate pieces),
  plus 12 interior holes (0.94 km²) and edge slivers. The listed `area_km2` net of
  separations is 769.55 km²; the earlier 773.15 counted the separations as gains.
  1982 union 685.51 km² (river excluded) vs 700.6 in T-2's notes.
- **Calgary annexation history:** `data.calgary.ca` g9nd-fuwf (`year_annexed`,
  `year_withdrawn`, `description` naming the Order), Open Government Licence – City
  of Calgary v2.1; dataset attribution "The City of Calgary". 62 rows; withdrawals
  are separate rows with no `year_annexed`. Replayed by year (annexations, then
  withdrawals) the union is 851.34 km² vs the GoA's 851.37; no river gap. The GoA
  polygon's 4 holes (-114.15, 50.97–51.00; 3.2 km²) are in the city layer too and
  cover no member.
- **Pieces inside the data years and who lost them** (shared edge with 2025
  neighbours, measured): Edmonton 2019-01-01 Sturgeon 0.16 km²
  (O.C. 360/2018; the layer prints 2018-06-18, corrected in `LAYER_DATE_FIX`) and
  83.0 km² from Leduc County **and Beaumont** (OIC 359/2018; its Schedule 1 does
  not say which lands were Beaumont's, so the layer's single polygon cannot be
  split). Calgary 2005 OIC 52/2005 22.86 km² (Foothills edge only) and OIC
  486/2004 0.88 km² (Rocky View edge only), matching `annexations.csv`'s two 2005
  rows; 2007 Board Order 333/2007, four parts, 102.3 km² (Rocky View); 2011 OIC
  123/2011 +0.71 km² (Foothills edge only) and OIC 43/2011 −0.57 km² (inside
  Foothills' 2025 polygon); 2023 OIC 364/2021 +4.28 km² (Rocky View edge only) and
  OIC 210/2023 −0.025 km² (inside Rocky View's 2025 polygon). The 2011 and 2023
  annexations moved no people, so `annexations.csv` lacks them; their losers are
  NOT yet read from the Orders.
- **Licences read 2026-12-06** through the Socrata stories API (both terms pages
  render in JavaScript); copies in `research/alberta-regional-viz/terms-2026-12-06/`.
  Default attribution statements: "Contains information licensed under the Open
  Government Licence – City of Edmonton." and "… – City of Calgary."

- **`data/boundary_pieces.csv`** (hand-built 2026-12-08): `region, layer_key,
  kind (annex|withdraw), effective, year, member, area_km2, basis, source`. One row
  per core piece after 1997; `basis` is `order`, `statcan` (92F0009X), `city_record`
  or `adjacency`; a date printed only by a city layer is not a basis. Orders read: MGB 018/11 (= O.C. 123/2011,
  Foothills, effective 2011-01-01, 71.6 ha); O.C. 43/2011 went to Foothills per the
  City's Land Use Bylaw amendment 31P2011. O.C. 364/2021 and 210/2023 are NOT read
  (the Municipal Affairs boundary document search errors from the box). Copies:
  `research/alberta-regional-viz/orders-2026-12-08/`.
- **`data/processed/boundaries_{edmonton,calgary}.geojson`** (`src/build_boundaries.py`):
  one feature per member and period, EPSG:4326, d3 ring order. Edmonton's 1982
  snapshot is 699.0 km² (T-2's notes: 700.6); 1980 is 334.4 km². Coverage: overlap
  ≤ 11 m², union drift ≤ 1,688 m² (slivers under 100 m² dropped after rounding).

- **`data/events.csv`** (hand-built 2026-12-10): `date, precision, region, kind,
  title, source`; 16 rows, 1979–2024. Each date is quoted at the precision of its
  primary source (decision 2026-12-06): the 1979 filing is a month (brief dated
  1979-03-20), the 1995 commission dissolution a year, and the 2011 withdrawal and
  both 2023 Calgary rows a year (layer years; their Orders are not read, A22).
  Sources are the documents in `research/alberta-regional-viz/t2_history_2026-12-05/`,
  `t2_fiscal_2026-12-05/` and `orders-2026-12-08/`, the two city layers, and StatCan
  92F0009X (`annexations.csv`). LAB Order 9241 is left out (O.C. 700/81 disapproved it).
  Not included, because no primary source for them has been read here: the Capital
  Region Board, the Edmonton and Calgary Metropolitan Region Boards, and the start of MSI.

- **`web/data/`** (`src/build_web_data.py`): what the map app loads, built from the
  committed files above. The two boundary files are byte copies; `panels.json` holds each
  region's members, `nr` share rows, caveat figures and events (the `funding` events are
  left out and logged), and Calgary's CMA note figures, from `member_assessment.csv`. Rebuild and commit it whenever one of its inputs changes:
  `tests/test_build_web_data.py` fails until then.

### Candidate sources — UNVERIFIED, not yet used
Carried over from the retired claude.ai spec (2026-10-01). None has been fetched
or checked here; verify licence, URL and coverage before adding a full entry above.
- **StatCan:** 2021 CSD profiles, commuting tables 98-10-0459 / 0460 / 0462, 2021
  boundary files (StatCan Open Licence).

- **AltaLIS municipal boundaries** (annual snapshot): Phase 3.
- **Police Funding Model** municipal tables, one XLSX, 2020-21 → 2024-25 (parked,
  decision 2026-09-30).
- **Alberta Regional Dashboard** CKAN exports; **ETS / Calgary Transit GTFS**;
  **Socrata** elections (Edmonton `32te-6grv`, Calgary `tty8-276j`), permits,
  assessment. None is needed by Phases 1–4 as scoped.
- **Homeward Trust PiT counts:** not OGL, so confirm the reuse terms first (parked).

