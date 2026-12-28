# stolen-base-lab

**What "high-crime area" actually measures.** A public, reproducible test of the claim that per-resident crime-rate differences between neighborhood "shells" reveal differences in *populations* — using the stolen-base estimator (Sherman et al.) on police calls-for-service data.

Result, in one line: **per-resident crime rates scale essentially one-for-one with measured presence (non-crime police demand) — under corrected count models, for nearly every crime category including homicide — so per-capita "shell" contrasts mostly count bodies, not people; what crime categories really differ in is relationship structure (known-network vs stranger-across-groups, measured in FBI NIBRS microdata).**

Full explainer: [`WRITEUP.md`](WRITEUP.md) · Test definitions & caveats: [`METHOD.md`](METHOD.md)

## Reproduce in 30 seconds

```
python scripts/run_tests.py        # stdlib only, runs from vendored data/
python scripts/fetch_austin.py     # re-pull raw inputs from public APIs (keyless)
```

`run_tests.py` output reproduces every number below.

## Headline results (Austin TX, calendar 2024, 648 census block groups, 1.08M residents)

| Test | Result |
|---|---|
| A — crime-rate ~ stolen-base (log-log) | slope **1.02**, corr 0.92, R² **0.84** |
| C — violent-rate ~ stolen-base | slope 0.99, R² 0.74 |
| B — bottom→top quintile | crime 33.8x vs stolen-base 16.9x |
| H — race controlled | with presence+income in model, composition coefficients ≈ 0.01/ppt; residual lives only in interpersonal-violence categories |
| D — presence-median split | crime 5.3x, violent 5.2x, **presence 5.5x** — ratios identical |
| E — block-group × hour cells (n=12,921) | slope 0.86 |
| F — per-BG night/day crime ~ night/day service | slope 0.53 (honest residual: consumption) |
| G — per-category scaling (quasi-Poisson, corrected 12-23) | nearly everything scales ≈0.7–1.2 with presence per resident: Child abuse 0.75 · Homicide **1.02** · Weapons **1.11** · Robbery 1.19 · Theft 1.14 · Trespassing 1.39 — the earlier "homicide 0.06 flat tail" was sparse-count compression, **withdrawn** |
| I1 — NIBRS victim×offender race pairs (TX/IL 2024 microdata) | cross-group violent encounters **0.2–0.6×** random-mixing expectation, within-group 1.2–3.4× — composition coefficients measure encounter-network adjacency |
| I2 — NIBRS victim residency | ≥**16%** of homicide victims (of known-status) are nonresidents of the reporting jurisdiction — the per-capita denominator is measurably contaminated (lower bound) |
| I3 — NIBRS relationship structure | Robbery 51–66% stranger; homicide 60–74% known — relationship-structure regime split holds outside Austin |
| I4 — NIBRS race vs LOCAL population (Austin/Chicago) | involvement skewed ×2.7 vs population share; cross-race pairs: homicide homophilous (Chicago O/E 0.45), robbery heterophilous (O/E 2.3–4.9) — expressive violence stays inside the known network, acquisitive violence hunts across group lines |

TEST G (corrected) is the crux: with a proper count model, virtually every CAD category — including homicide and weapons — scales ≈1 with who is physically present. The per-capita shell denominators count a population that is not the exposure base. Lethal and domestic categories are real and place-bound, but their distinction from volume crime is in **relationship structure** (NIBRS I3/I4: known-network vs stranger-across-groups), not in failure to scale with presence.

Citywide, crime calls per non-crime service call is **flat across all 24 hours** (0.17–0.25, 1.3x peak at 2 a.m.): risk per encounter barely varies — encounters move around.

## Figures

![category regimes](figures/category_regimes.png)
![presence scaling scatter](figures/stolen_base_test.png)

## Layout

```
data/     austin_cfs_2024.json   grouped CAD: block group x category x count (2024)
          austin_hourly.json     block group x hour, crime & service
          austin_bg_test.json    assembled BG table (pop, crime, stolen base, violent)
          austin_bg_attrs.json   ACS income + land area per BG
          austin_bg_shells.json  BG table + shell classification (sentinel-corrected 12-23)
          fbi/                   NIBRS microdata slices + test_I*_results.json
METHOD.md       exact categories, endpoints, test definitions, caveats
WRITEUP.md      publishable explainer of the whole result
THREAD.md       X thread version
docs/     reviews/               external review packets + verdicts
          review_fixes_2026-12-23.txt   corrected TEST-G/B/H output (fix_review.py)
scripts/  run_tests.py           reproduce all tests from data/ (stdlib)
          test_i4.py             TEST-I4 race-vs-local-population harness
          fix_review.py          corrected G/B/H + sentinel shell reclassification
          fetch_austin.py        re-fetch raw inputs (public keyless APIs)
          sb_plot.py regime_plot_v2.py   figures
```

## Data sources (public, no keys, no FOIA)

- Austin APD 911 Calls for Service 2023–2026 — data.austintexas.gov Socrata `e687-fx2y`
- ACS 2023 5-yr B01003/B02001/B03002/B19013 — Census keyless table API
- Austin census-block-group boundaries (`dwa9-qvcr`) for land area
- FBI CDE NIBRS 2024 incident microdata (TX/IL/CA) — cde.ucr.cjis.gov
- Long Beach PD RIPA stop-level microdata 2024 (8,286 stops) — data.longbeach.gov `police-stop-data-ripa-copy`

## Figures & citation

All figures: `figures/` (gallery + captions in `docs/FIGURES.md`; regenerate via `scripts/*_plot.py` + `scripts/stamp_sources.py`).
Reports: `WRITEUP.md` (shell-chart stolen-base decomposition) and `WRITEUP_rarity.md` (the "it's only 1%" rarity audit — homicide numbers, racial breakdown, victim/offender concordance test; shareable graphic: `figures/cross_city_skew.png`).
Cite as: **Alex Bone (@cryptus_radarus), *stolen-base-lab*, github.com/vikingdude81/stolen-base-lab (CC0), 2026.**

## Honest limits

One mid-size metro, one year; call-coded not adjudicated; service calls proxy police-visible activity (sleeping residents are invisible to the stolen base, which if anything *weakens* the presence story); pseudo-counts and floors documented in METHOD.md; Austin's own shell spread is small — full extreme-shell replication (Rust Belt metros, victim-residence flow matrices, LEHD daytime validation) is in progress.

## License

Code and data: CC0 (public domain). Findings are reproducible from `data/` with zero dependencies beyond Python 3.
