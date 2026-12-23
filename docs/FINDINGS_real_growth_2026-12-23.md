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
