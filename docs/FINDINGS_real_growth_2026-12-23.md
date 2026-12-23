# Findings: does the City's real-growth estimate settle A12?

Run 2026-12-23 (S44) for T-17 / A12. Tests the City of Edmonton's estimate in
FCS02483 (document 226114, 2024-06-19) against `member_assessment.csv`.

## The City's figures

Non-residential real growth, 2022 dollars, 13 EMRB members:

| City's years | Total | Edmonton | Other 12 |
|---|---|---|---|
| 2010–2022 | $29.9B | $12.4B (41%) | $17.5B (59%) |
| 2018–2022 | $7.7B | $2.7B (35%) | $5.0B (65%) |

Its method, footnote 7, in full: "Regional growth figures are estimated by
comparing year-over-year assessment change while factoring out market value
shifts using common assumptions." It also gives annual growth per capita:
$1,023 in Edmonton, $3,859 in the other 12.

## Criteria fixed before any growth figure was computed

Basis: `nr_linear` (the City's Table 2 basis, matched to the dollar in the 2024
report), City year = report year − 2, CPI Alberta to 2022 dollars. `nr` is
reported beside it.

- **R (the estimate restates the share).** Apply one market shift, the same for
  Edmonton and the other 12, sized so the total matches the City's. If the
  split then comes out within 2 pp of 41% and of 35%, the estimate is
  consistent with assuming equal revaluation on both sides. That is the thing
  A12 asks, so the estimate cannot test it, and A12 stays UNVERIFIED.
- **If R fails**, compare the fall in a quantity-only share (base value plus the
  City's real growth) with the actual fall. Two thirds or more of the actual
  fall: supports A12 for 2010–2022. One third or less: evidence against it.
  Between: mixed.

Either way the estimate says nothing about 2023–2025 or about Calgary.

## Verdict: A12 stays UNVERIFIED

**Settled by the slides, last section:** the City's estimate applies Edmonton's
own yearly market shift to the ring. It assumes what A12 asks and cannot test it.
The sections between are the run in the order it happened.

Criterion R holds for 2010–2022 and is borderline for 2018–2022, so it is not
met as written. The fallback rule then reads "supports A12 for 2010–2022".
A12's status does not move on that, for two reasons: the estimate behaves
almost exactly as if equal revaluation had been assumed, and the one
independent measure we hold points the other way.

### R: one market shift for all 13 members

Share of real growth in Edmonton, with the total forced to the City's:

| Years summed | Constant shift | CPI plus a constant | City |
|---|---|---|---|
| 2010–2022, 13 changes (from 2009) | 41.5% ($12.40B / $17.50B) | 42.2% | 41% |
| 2010–2022, 12 changes (from 2010) | 41.2% | 41.8% | 41% |
| 2018–2022, 5 changes (from 2017) | 30.0% | 31.0% | 35% |
| 2018–2022, 4 changes (from 2018) | 32.7% | 33.6% | 35% |

- The long window passes in every form. The City's own figures imply a shift of
  −0.35% a year for Edmonton and −0.35% for the other 12 (13 changes), or
  −0.71% and −0.67% (12 changes).
- The short window passes in one form of four. There the City's figures imply
  Edmonton property losing 0.3 to 0.5 points a year more than the ring's.
- The test can fail: over 2010–2022, revaluing the ring one point a year faster
  than Edmonton would give 48%, and one point slower 34%.
- FCS02483 does not say how many changes it summed. Its slide 22 shows 13 yearly
  values, 2010 to 2022.
- On `nr` (without linear) the long window gives 45.0% to 45.8% and fails, as
  expected if the City worked from the table basis, `nr_linear`.

Equal revaluation could be what the City measured or what it assumed. "Common
assumptions" reads as the second. The report does not say, and the split cannot
tell them apart.

### Fallback: quantity-only share

| | Actual fall | Fall from the City's real growth alone | Ratio |
|---|---|---|---|
| 2010–2022 (from 2009) | 10.81 pp | 9.81 pp | 91% |
| 2018–2022 (from 2017) | 3.27 pp | 2.57 pp | 79% |

Both pass two thirds. If equal revaluation was assumed, they pass by
construction.

### Independent check: building permits (added after the result was seen)

FIR Schedule ST, commercial plus industrial permit value, 2018–2022, 2022 dollars:

| | Edmonton | Other 12 | Edmonton's share |
|---|---|---|---|
| Permits | $7.0B | $7.9B | 47% |
| Permits less Sturgeon County's 2019 value | $7.0B | $2.8B | 72% |
| City's real growth | $2.7B | $5.0B | 35% |

Permits put more of the new construction in Edmonton than the City does. They
are weak evidence: self-reported construction cost, with no demolitions or land,
and industrial permits include machinery that `nr_linear` excludes. One
untraced value moves the share by 25 points.

## Added the same day: the City's Fiscal Gap report (236515)

FCS02218 Attachment 1 (2024-10-09), text held since 2026-11-27 and missed by the
run above. It repeats the $29.9B estimate and adds three things.

1. **Edmonton's own real growth**, sourced to the City and not to the equalized
   reports: $8.6B over 2014–2023, 2024 dollars (p. 101). Annual growth fell from
   $1,600 per capita in 2015 to $365 in 2023 (p. 94, smoothed over three years).
2. **The regional estimate's source**: equalized reports, cited as 2012–2024 (p. 95).
3. **Unequal revaluation, in the City's words** (p. 98): office fell from 21% of
   Edmonton's non-residential assessment in 2010 to 10% in 2024, and Edmonton
   held most of the region's office space.

Set against the core's `nr_linear`, with the $8.6B spread evenly in real terms:

| If "2014–2023" means | Core value | Real growth, nominal | Property already there |
|---|---|---|---|
| assessment years | $41.23B → $41.32B | $7.33B | −$7.24B (−17.6%) |
| tax years (assessment 2013–2022) | $37.96B → $40.88B | $7.15B | −$4.22B (−11.1%) |

So existing non-residential property in Edmonton lost value over the decade in
which most of the share's fall happened. The core half of A12 is answered:
revaluation was part of the fall. The ring half is not: no source here splits
the ring's rise, so how much of the fall is revaluation stays unknown. The even
spread and the match between the City's roll and equalized values are assumptions.

## Added the same day: the slides (226116) show the method

Slide 22 charts real growth per capita by year for Edmonton and for the other 12,
2010 to 2022. The bars were measured from the PDF (gridlines as the scale) and
turned into dollars with our population series, then scaled to the City's totals.

For each year, take the market shift implied by Edmonton's own bar and our
Edmonton values, apply it to the ring's values, and compare the growth that
leaves with the City's ring bar:

| Shift applied to the ring | Correlation, 13 years | RMS error |
|---|---|---|
| Edmonton's own, same year | 0.98 | $0.18B |
| None | 0.39 | $1.00B |
| CPI | 0.48 | $1.16B |
| Edmonton's 13-year mean | 0.39 | $0.99B |
| Edmonton's own, one year early or late (unscaled) | −0.10, 0.01 | $1.2B, $1.3B |

Shuffling Edmonton's shifts across years 5,000 times never got below $0.50B.
The largest gap is 2022, where the method gives −$0.43B and the ring's bar sits
at zero. So "common assumptions" means Edmonton's market shift for everyone.
This is inferred from the figures; the City has not said it.

What that leaves: the 41% / 59% split is right only if ring property was
revalued like Edmonton's, office buildings included. If the ring's property held
its value better, the City overstates the ring's growth.

CR_8017 (88576, 2021, p. 3) adds a City-only statement: over the five years to
2020 the non-residential base fell by $2.6B, because existing property "dropped
more in value than it has gained in new construction". That agrees with the
table above for Edmonton.

Slide 19 prints Edmonton's share for 2008–2022. All 15 values match our
`nr_linear` series at report year − 2 (`test_every_year_matches_the_citys_share_slide`),
which closes the gap A1 had left.

## What would settle it

From the City: confirmation of the method above; its own yearly growth is on the
slides. From the ring municipalities, which now matter most: assessment change split into growth and market value, which
their assessors calculate from the roll.

No published number rests on the City's estimate. The page's caveat, that the
share falls "through new construction or through revaluation", stays right as
written. The $29.9B figures should not go on the page without the method.

Scripts: `/home/opc/research/alberta-regional-viz/real_growth_2026-12-23/`
(`real_growth.py`, `followup.py`, `own_roll.py`,
`slides_digitize.py`, `yearly.py`).
