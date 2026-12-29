# Figure gallery — stolen-base-lab

All figures regenerate from committed JSON via `scripts/*.py` (run with `E:/lpf_pipeline/.venv/Scripts/python.exe`), then `scripts/stamp_sources.py` appends the citation strip.
**Citation for all figures:** Alex Bone (@cryptus_radarus), *stolen-base-lab*, github.com/vikingdude81/stolen-base-lab (CC0). Primary data: Austin CAD 2024 (data.austintexas.gov e687-fx2y), FBI CDE NIBRS 2024 microdata, Long Beach PD RIPA stop data 2024 (data.longbeach.gov), ACS 2023 (B02001/B03002/B19013).

## Phase 1-2 — presence vs residents (Austin)
- **stolen_base_test.png** — crime calls vs non-crime service calls per 1k residents, 648 block groups: slope 1.02, R² 0.84. Crime scales ~1:1 with who is *present*, not who is *registered*.
- **category_regimes.png** — quasi-Poisson per-category scaling (erratum-corrected, replaces withdrawn "flat tail"): nearly every category scales 0.7–1.4 with presence; composition residual concentrates in interpersonal-violence cats.
- **shell_replication.png** — within income/density shells the slope stays ~1 and risk-per-presence barely differs (S1/S2/S3 0.184/0.195/0.221): the effect is not a proxy for neighborhood class.

## Phase 4 — NIBRS national structure (TX + IL, 2024)
- **nibrs_pair_oe.png** — TEST I1 victim×offender race-pair O/E vs fixed-margin independence: within-group pairs 1.2–3.4× expected, cross-group 0.2–0.6×. Encounter-network adjacency signature. (Erratum-corrected offense mappings, 2026-12-23.)
- **nibrs_residency_bounds.png** — TEST I2 denominator leak with assumption-free bounds: homicide nonresident share 9.2–45.8% TX, 11.3–37.7% IL; residency field optional, 37–75% blank. The point estimate is NOT a lower bound.
- **relationship_structure.png** — TEST I3 relationship structure (all-pairs base): homicide/agg assault majority known-acquaintance; robbery skews stranger; 18–44% relationship-blank caps precision.
- **shares_vs_population.png** — TEST I4 involvement shares vs ACS city population share (Austin/Chicago/LA/Long Beach): Black *victim* share ≈ population share in every large-n cell; known-*offender* share escalates ×2–3.5.
- **cross_city_skew.png** — TEST I4 skew bars (involvement share / population share), victims vs offenders × crime × city.

## Phase 6 — enforcement contact stage (Long Beach RIPA 2024)
- **over_policing_lb.png** — TEST I5 stop shares vs residents (Black 2.06×, Hispanic 1.00×, White 0.72×, Asian 0.47×) and search-rate vs corrected evidence-yield bubble. Corrected yields (erratum 2026-12-23): Black 21.9% vs White 13.5% per search — the old "yield parity" claim is withdrawn; Black search rate is 1.5× overall, 2.64× within traffic stops.
- **counterfactual_lb_i6.png** — TEST I6 accounting scenarios: Black stopped at White per-capita rate → arrests 226→79; White at Black rate → 110→314 ("white crime" triples with zero behavior change). Policy effect unidentified — CF-A2 traffic-first removal → 196 not 79.

## fig_gap_ladder.png — the "what survives" ladder (2026-12-28)
Dumbbell per crime category: victim-record skew (open) -> offender-record skew (filled), sorted by ANOVA-clustered victim->offender gap; homicide gold in both panels. Dagger = permutation role-swap verified. Source: scripts/make_gap_figure.py over crime_race_map / anova_crime_race / permutation_skew results JSONs.
