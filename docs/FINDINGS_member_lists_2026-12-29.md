# Findings: the member lists, 2026-12-29

Audit ledger "Never audited" 5: is `data/regions.csv` the membership it claims to be?
Correctness audit. Sources are saved in
`/home/opc/research/alberta-regional-viz/member_lists_2026-12-29/`.

## 1. The 13 and 8 members: PASS

- The Alberta government's page (`alberta.ca/municipal-growth-management-boards`, read
  2026-12-29) lists 13 Edmonton and 8 Calgary board members. Both lists match
  `regions.csv` name for name.
- The EMRB's own site (`emrb.ca`, read the same day) lists the same 13 at its dissolution.
- Strathmore and Wheatland County left the Calgary board in spring 2022 (local press says
  March 31 or April 1), so "2025 membership" correctly leaves them out.
- Not read: the two regulations (AR 189/2017, AR 190/2017). King's Printer and CanLII
  refuse automated requests. The province's page has no date.
- **No test pinned either list.** Added
  `tests/test_build_share_series.py::test_members_are_the_two_boards_published_lists`.

## 2. FIR codes: PASS

Every `fir_code` and `absorbed_fir_codes` value in `regions.csv` carries the expected
municipality's name in the FIR files, including the four absorbed villages.

## 3. Dissolutions into a member: already answered

Run 2026-10-02 (four villages found and summed in), guarded by
`test_every_vanished_municipality_is_classified`. The ledger entry had not been updated.

## 4. "City of Calgary (Part II)": probably annexed land assessed on Rocky View's basis

- Municipal Government Board Order 1 (1995-06-06) recommended moving East Springbank from
  Rocky View to Calgary on 1995-07-01. Clause 4 has Calgary assess and tax it from 1996
  "on the same basis and as if they had remained within the Municipal District".
- The City's annexation page lists that order as O.C. 487-1995. It also lists two older
  orders, from 1956 and 1961, whose land is still assessed on the former county's basis.
- That would explain a second Calgary row in the 1998 report. **It is an inference:** no
  source uses the words "Part II", and which orders' land the row covers is unknown.
- On this reading the land is inside Calgary, so summing the row into Calgary
  (DECISIONS 2026-09-28) stands. No number changes.

## What this run got wrong

- It took ledger entry 5 as three open questions. One had been answered on 2026-10-02.
- The first idea for Part II was East Springbank alone. The row holds $103M of
  non-residential assessment, which is a lot for an acreage area, so the older annexed
  land may be in it too. The claim was widened to "annexed land".
- The code check compares names within FIR, so it would miss an error that FIR itself makes.
