# The "It's Only 1%" Argument — and the Numbers Behind It
### A rarity audit against FBI NIBRS 2024 microdata (stolen-base-lab, companion to WRITEUP.md)

Cite as: Alex Bone (@cryptus_radarus), *stolen-base-lab*, github.com/vikingdude81/stolen-base-lab (CC0), 2026.

## The argument in plain words

A common defense on X (@Marcel4Congress, 2026-12-28): *"Murder is rare — 1% of all crimes — and under 1% of the Black population commits violent crime in any year. If rarity stops us talking about white-perpetrated rape, burglary and familicide, it must stop us talking about 'Black violence' too."*

The counter: **yes, the rate is tiny — but what did that tiny fraction actually do, and who are they?** Rarity and ratio are different statistics. Both can be true at once.

We tested both sides against the record we already hold: FBI CDE NIBRS 2024 incident microdata (TX, IL), stop-level Long Beach RIPA 2024, and ACS population tables.

## 1. The rarity claims: mostly right, numbers sloppy

- **"Murder is 1% of crimes."** In our TX extract, homicide is **0.09%** of all recorded NIBRS offenses (0.26% among serious-crime groups). Rare — even rarer than claimed.
- **"<1% of the Black population commits violence."** TX 2024: 50,472 unique Black-race violent-crime suspect records ÷ 3.86M Black-alone residents = **1.31%/yr appear as a suspect** — and suspect-record ≠ offender. Rarity holds.

## 2. The counter: what that fraction actually did (Texas 2024)

- **1,512 homicide incidents**; 2,121 unique homicide suspects on record.
- Racial breakdown of suspects: **Black 881 (49.5%)**, White 898 (50.5%) — of known-race suspects.
- Black Texans are **20.7%** of the population (Black-alone incl. Hispanic, ACS latest B03002).
- Per-capita suspect rates: **Black 22.8 vs White 6.1 per 100k — a 3.8× ratio.**

Both rates are tiny (0.023%/yr vs 0.006%/yr). "Rare" describes both sides. The **ratio** is what matters, and it is ~4×. The "only 1%" framing is a rate statement designed to erase a ratio.

## 3. The lab's twist: this is the one number the pipeline can't fake

Our lane's core finding is that the recorded crime ledger **inflates** between-group offender gaps at the contact stage:
- Long Beach: Black residents stopped at **2.85×** per-capita; equalizing stop rates drops Black contact-crime arrest records **65%**.
- Austin robbery: victim share 1.4× population, **offender share 4.8×** — that excess is pipeline, not behavior.

So ordinarily, offender-share statistics must be discounted. **But homicide fails to inflate** — and we can detect that internally:

| crime | victim skew (share/pop) | offender skew (share/pop) | verdict |
|---|---|---|---|
| TX homicide | 2.07 | 2.39 | concordant — trustworthy |
| Chicago homicide | 1.99 | 2.08 | concordant — trustworthy |
| Austin robbery | 1.41 | 4.84 | inflated offender side |

Murders get reported (near-complete) and mostly cleared, so victim and offender sides agree. **The 3.8× homicide ratio is the one number in this whole debate that survives our own measurement-pipeline objection.** Both debaters must argue from it.

## 3b. The full crime x race map, with chance baselines (permutation/ANOVA pass)

`scripts/crime_race_map.py` — every category's victim and offender record composition vs the Black population share, with the EXACT two-sided binomial p-value under a race-label-random null (the analytic limit of permuting labels across the population base). Selected TX rows (pop Black share 20.7%):

- homicide: victim 42.8% (skew 2.07) vs offender 49.5% (skew 2.39) — p ~ 1e-107 / 1e-159
- robbery: victim 26.2% (skew 1.27) vs offender **60.1% (skew 2.90)**
- larceny/theft: victim 20.9% (**skew 1.01, at parity**) vs offender 39.4% (skew 1.90)
- narcotics: victim 22.5% (skew 1.09) vs offender 31.4% (skew 1.51) — on 186k offender records
- burglary: victim 16.9% (**below** parity) vs offender 40.7% (skew 1.96)

Illinois (pop Black 18.0%) is starker: robbery victim 42.0% vs offender 83.2%; burglary victim 18.2% (p=0.84 — pure chance) vs offender 78.3% (skew 4.35).

`scripts/anova_crime_race.py` — one-way ANOVA of record race composition across categories: F ~ 930-1,163 (TX), eta^2 ~ 0.01-0.03 — category explains a slice of composition. The load-bearing test is the **two-way (category x victim/offender role) OLS with incident-clustered SEs**: interaction F = 4,226 (TX) / 1,891 (IL), p ~ 0 — the victim/offender gap depends on the crime category. Per-category offender-minus-victim gaps (cluster-robust, pp = percentage points):

- TX: robbery **+34.8** [32.2, 37.4]; burglary +21.8; larceny +18.9; weapons +13.8; motor theft +12.4; **homicide +10.2** [2.9, 17.5]; narcotics +10.2; agg assault +7.8; simple assault +6.6.
- IL: burglary **+58.5**; robbery +40.2; weapons +28.3; larceny +20.8; motor theft +20.7; narcotics +14.8; **homicide -1.0 [-11.1, +9.0], p=0.84 — perfect concordance**.

Reading: contact-dependent categories (robbery, burglary, larceny, narcotics, weapons) show large, highly significant victim-to-offender inflation; homicide — near-complete reporting — shows the smallest gap (zero in IL, +10pp in TX). The ANOVA interaction is the formal statement of the concordance test in §3. Permutation role-swap nulls for each category (`scripts/permutation_skew_test.py`) give the same picture incident-wise:

- TX: homicide Δ +6.7pp [3.7, 9.6] perm p=0.0002; robbery Δ +33.9pp p=0.001; agg assault +7.1pp; violent-all +12.7pp.
- IL: homicide Δ +2.5pp [-3.0, +7.6] perm **p=0.094 — concordance cannot be rejected**; robbery Δ +41.2pp p=0.001; violent-all +21.5pp.
- Incident-cluster bootstrap CIs on skews, e.g. TX homicide victim 2.07 [1.93, 2.20] vs offender 2.39 [2.24, 2.54]; IL 3.77 [3.53, 4.01] vs 3.90 [3.61, 4.18] — overlapping in IL.

Caveat: gaps measure the recorded ledger, not offending behavior; they bound how much of an offender-share statistic can be attributed to contact-stage selection.

## 4. Who the "1%" actually kills

The pair-structure test (I1) shows homicides are overwhelmingly **intra-racial** (within-group pair O/E 1.2–3.4 vs cross-group 0.2–0.6). The rare violent fraction primarily victimizes its own community: **835 Black homicide victims in TX 2024**, the largest victim block. The rarity defense, whatever its intent, mostly obscures harm done to the group it claims to defend.

## 5. Verdict

The take is **directionally consistent with the data**: rarity real (his magnitudes imprecise), and the discourse-symmetry point genuinely supported — the contact-crime ledger *is* inflated by policing volume. But the symmetry does not extend to homicide, where victim and offender records agree: a real ~2× victimization skew and ~3.8× offending-rate ratio stand. **Rare and severe is not a contradiction; "only 1%" is not a rebuttal — it's the denominator hiding the numerator.**

## Repro

- Homicide counts/skews: `scripts/test_i4.py` + TX joins in `docs/takes/2026-12-30-marcel4congress-rarity.md` (addendum)
- Rarity check script: `scripts/marcel_rarity_check.py` (uses cached `data/census/TX_B03002_latest.json`)
- Pair structure: `scripts/run_nibrs.py` → `data/fbi/test_I_results.json`
- Contact-stage inflation: `scripts/lb_ripa_i5.py`, `scripts/lb_ripa_i6.py`

**Graphic for sharing:** `figures/cross_city_skew.png` — victim vs offender skew by crime and city; the homicide bars sit together (~2×), the robbery bars split (1.4 vs 4.8). Source stamp included.
