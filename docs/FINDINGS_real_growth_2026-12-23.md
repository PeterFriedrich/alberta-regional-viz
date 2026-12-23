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
- The City does not say how many changes it summed. Its per-capita figures fit
  neither count exactly ($997 / $3,583 with 13, $1,068 / $3,847 with 12, on our
  population series, against its $1,023 / $3,859).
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

## What would settle it

From the City: the yearly market shifts it used, whether they differ by
municipality, and real growth by year and municipality. From the ring
municipalities: assessment change split into growth and market value, which
their assessors calculate from the roll.

No published number rests on the City's estimate. The page's caveat, that the
share falls "through new construction or through revaluation", stays right as
written. The $29.9B figures should not go on the page without the method.

Scripts: `/home/opc/research/alberta-regional-viz/real_growth_2026-12-23/`
(`real_growth.py`, then `followup.py`).
