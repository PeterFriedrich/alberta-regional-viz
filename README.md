# alberta-regional-viz

How Edmonton's assessment base and tax levy compare with other Alberta
municipalities. Sibling of [`edmonton-tax-viz`](https://github.com/PeterFriedrich/edmonton-tax-viz)
— separate data, separate outputs, same workflow apparatus (this repo was
instantiated from [`cc-data-project-template`](https://github.com/PeterFriedrich/cc-data-project-template)).

**Status (2026-09-18): scoping.** No pipeline code, no data downloaded. The
two candidate data tracks, what each was verified to support, and the open
decisions are in `docs/SCOPE_candidates.md`; the 2026-07 feasibility spike is
`docs/SPIKE_regional_lens.md`.

## Working on it

```bash
./bootstrap.sh                          # hooks path, venv, guards
.venv/bin/python -m pytest tests/ -q
```

`CLAUDE.md` is the entry point for a Claude Code session; `TODO.md` is the
backlog; `CONTRIBUTING.md` is the spec-before-code pipeline.

## Licence

Four different things live here and they are licensed differently:

| What | Licence |
|---|---|
| Code — `src/`, `scripts/`, `tools/`, `notebooks/`, the page in `web/`, tests, CI | [MIT](LICENSE) |
| Written analysis — `docs/`, `session-summary/`, `data/DATA.md`, `TODO.md`, `CONTRIBUTING.md`, this README | [CC BY 4.0](LICENSE-docs) |
| Data — `data/`, `web/data/` | Not mine to license — see below |
| Vendored libraries — `web/vendor/` | Their own: d3 is [ISC](web/vendor/d3-7.9.2.LICENSE.txt) |

The data is derived from public government releases and stays under its
upstream terms: the **Open Government Licence – Alberta** (Municipal Affairs
equalized assessment, Financial Information Returns) and the **Statistics
Canada Open Licence** (population, census counts, CPI). Both permit
redistribution of derived work with attribution, which is why it can be
committed here — but if you reuse it, the attribution obligation runs to those
publishers directly, not through me. [`LICENSE`](LICENSE) has the full scope
split; [`data/DATA.md`](data/DATA.md) has per-source provenance.

This is an independent project — not affiliated with, nor endorsed by, the
Government of Alberta, Statistics Canada, or any municipality.
