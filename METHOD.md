# Stolen-Base Prototype — Austin CAD 2024

**Question:** do per-resident crime-rate differences across neighborhoods mostly reflect *presence* (bodies around) rather than resident propensity? (Sherman et al. stolen-base logic; Diogenes "shell" debate, 2026-12-23.)

**Data (all public, no keys):**
- CAD: data.austintexas.gov Socrata `e687-fx2y` (APD 911 Calls for Service 2023–2026), year 2024, server-side `group by blkgpnm, geoid, final_problem_category` (16,159 grouped rows).
- Population: ACS 2023 5-yr B01003 by block group via keyless endpoint `https://data.census.gov/api/access/data/table?id=ACSDT5Y2023.B01003&g=050XX00US{county}$1500000` (api.census.gov itself now demands a key).
- GEO_ID `1500000US<12digit>` maps 1:1 to CAD `geoid`.

**Classification of the 40 `final_problem_category` values:**
- CRIME (19): Auto Theft, Simple/Aggravated Assault, Shoot/Stab, Theft, Burglary, Robbery, Sex Crimes, Homicide, Arson, Weapons, Intimidation, Drugs, DUI, Property Damage, Fraud, Prostitution, Viol PO/Bond, Child Abuse.
- SERVICE / stolen base (14): Disturbance, Welfare Check, Alarms, Suspicious Things, Crashes, Traffic Stop/Hazard, Assistance, Missing Persons, Animal, Deceased/Injured, Lost/Found, Administrative, Trespassing, Disorderly.
- VIOLENT subset (8) for the homicide-adjacent claim.
- Excluded ambiguous: Other, missing, Warrants/RTA, Evading/Resisting, Person Stop/FO, Bomb.

**Sample:** 648 block groups, pop ≥ 300, calls ≥ 5, covering 1.08M residents (Travis + Williamson + Bastrop).

**Results:**
- TEST A (log-log, n=648): crime-rate-on-stolen-base **slope 1.02, corr 0.92, R² 0.84** — crime per resident scales ~1:1 with presence per resident. 84% of log crime-rate variance = presence alone.
- TEST B (bottom→top quintile by crime rate/1k): per-BG mean rates **33.8x**, stolen-base **16.9x** (canonical: scripts/run_tests.py), violent 1.32→55.7 (**42.2x**).
- TEST C (violent rate, n=620): slope 0.99, corr 0.86, R² 0.74.
- TEST D (presence-median split, aggregate per-100k): crime ratio **5.3x**, violent ratio **5.2x**, stolen-base ratio **5.5x** — the risk ratio *equals* the presence ratio; violent crime per person present is actually slightly LOWER in the high-presence half.

**Caveats (state them):** one mid-size metro, one year; CAD service calls proxy police-visible activity (residents in bedroom BGs, visitors in commercial BGs) so they blend presence and activity density; crime categories are call-coded not adjudicated; crime-vs-resident rates for non-resident victims are still misattributed — which is exactly the point.

**Verdict:** predicted collapse confirmed. "28x risk" contrasts of the shell-chart kind are substantially crowd counts, not people differences.

---

## Phase 2 addendum (same day)

- TEST G (per-category slope on stolen base, n=644): ~~two-regime gradient… Resident-scaled: Child Abuse 0.31, Weapons 0.19, Arson 0.10, Homicide 0.06, Prostitution 0.00~~ **SUPERSEDED 2026-12-23 — see Phase 5 addendum: the low end was sparse-count compression; with a quasi-Poisson count model nearly ALL categories scale ≈0.7–1.2 with presence.** Falsification control (DV-family flatness) also retested in Phase 5.
- TEST E (BG×hour cells, n=12,921, `austin_hourly.json`): slope 0.86, corr 0.69. TEST F (per-BG night/day crime ratio ~ night/day service ratio, n=415): slope 0.53, corr 0.34 — night residual is consumption-weighted, not shell-weighted. Metro crime/service ratio flat 0.17–0.25 all day (1.3x peak @02h).
- SHELL REPLICATION (`austin_bg_shells.json`): shells by density tertile + income<0.8×metro-median: S1 suburban 402 BG/682k, S2 rural-poverty analog 84/125k, S3 dense core 162/277k. Austin's own between-shell spread is small (S3/S1 crime 1.3x, presence 1.0x, risk-per-call 1.21x) — Austin is not a city of extreme shells. WITHIN every shell the collapse is perfect: slopes 1.00/1.08/1.01, corr 0.92/0.93/0.90. Full national-shell spread needs Rust Belt metros (phase 3).
- Chicago CAD removed from portal (404, catalog entries stale); LAPD CFS `xjgu-z4ju` public but RD-granular only (no micro-geo) — phase 3 candidate with RD→population apportionment.
- Figures: `category_regimes.png` (TEST G + hourly flatness) via `regime_plot.py`. Docs: `WRITEUP.md` (publishable), `THREAD.md` (X thread).

---

## Phase 3 addendum — race composition (TEST H, same day)

Question: once presence and income are in the model, does the **racial composition of the resident population** still explain crime rates, and where does any residual live?

Inputs added: ACS 2023 5-yr **B02001** (race alone) + **B03002** (Hispanic) per block group (`data/austin_bg_race.json`, keyless data.census.gov endpoint). B03003 NH-cross-tab is a 3-row stub on this endpoint — race-alone + Hispanic categories used instead; multicollinear white/hisp handled by dropping white from the model.

- **TEST H1** — log crime-rate ~ log stolen-base + %black + %hisp + log income (n=601):
  presence **+0.960**, income **−0.164**, %black **+0.010/ppt**, %hisp **−0.007/ppt**, R² 0.87 vs 0.84 presence-only. Race composition adds a small increment to an already presence-dominated model; the Black-share coefficient survives income control (+0.011 without it).
- **TEST H2** — log risk-per-encounter (crime calls / service calls) ~ composition + income (n=601, R² 0.19): income −0.132, %black +0.009/ppt, %hisp −0.007/ppt. Per-encounter risk varies mostly with deprivation, weakly with composition.
- **TEST H4** — per-category composition coefficients (presence+income controlled): the Black-share residual concentrates in **interpersonal-violence categories** (Shoot/Stab +0.021, AggAssault +0.014, Auto Theft +0.012, DUI +0.012, Child Abuse +0.011, Simple Assault +0.010) and is ~zero or negative in volume/administrative ones (Theft −0.001, Drugs 0.000, Sex Crimes +0.002, Burglary +0.002, Prop Dmg −0.002). Hispanic share is negative or nil everywhere.
- **Interpretation (honest):** composition is not an independent driver of the aggregate per-capita spread — presence carries it. The residual composition signal is category-selective and lands on the violent tail (Phase 5 retest: individually SIG after Bonferroni; direct difference tests weak): a **place/network effect** (segregated contact geometry), not a property of "the people in the shell." A composition coefficient estimated from residential aggregates cannot distinguish "who lives here" from "which encounter networks touch here" — that identification needs victim/suspect residence × incident location (NIBRS), phase 4.
- **Caveats:** one metro; race coefficients are associational with the usual place-based confounds (policing intensity, institutional geography — note Weapons +0.005 but Drugs 0.000: enforcement-mix visible); CAD crime coding ≠ adjudication; no victim-side race in Austin CAD (no victim/offender demographics; arrest datasets carry suspect race only, and Austin's are off-portal — phase 4 target: FBI CDE NIBRS victim×offender race matrices nationally).

---

## Phase 4 addendum — FBI NIBRS microdata (TEST I, 2026-12-23)

Question: Austin CAD has no victim/offender demographics and no victim residence. Can the **who** (network adjacency) and the **where-the-denominator-leaks** (nonresident victims) be measured directly from federal incident data?

Inputs: FBI Crime Data Explorer NIBRS 2024 — full incident-level state microdata for **Texas** (1.46M incidents, 1.64M victims, 1.65M offenders) and **Illinois**, plus national NIBRS pivot tables 2024/2025 (Tables 3/7/11/16/24–26). Fetch recipe: `GET /LATEST/s3/signedurl?key=*** (CDE 'Crime Incident-Based Data by State'). Analysis: `scripts/run_nibrs.py` → `data/fbi/test_I_results.json`. Note NIBRS 2024 uses two-digit race codes (10 White, 20 Black, 98/99 unknown/NA) and lettered residency (R/N/U); relationship code **24 = stranger** (9 = friend — easy trap).

- **TEST I1 (pair-level race mixing vs fixed-margin independence expectation)** — among victim-offender linked pairs with both sides known W or B:
  - TX statewide homicide (n=2,087 pairs): same-group O/E = 1.45 (WW), 1.81 (BB); cross-group = 0.48 (WB), 0.30 (BW).
  - Austin PD: homicide BB 1.82; agg-assault BB 2.29, BW 0.46; simple assault BB 2.46, BW 0.34.
  - Chicago PD: homicide WW 3.42, BB 1.21; WB 0.32, BW 0.24; simple assault BW 0.18.
  - Read: violent encounters are **2–5× rarer across group lines** than residential composition would predict under random mixing. The TEST H composition coefficient is therefore largely an *adjacency-to-one's-own-encounter-network* parameter, not a per-capita propensity. This is the network object bearer theory predicts: the shells carry the statistic, the pairs live in the contact graph.
- **TEST I2 (victim residency decomposition — the denominator leak, measured)** — among victims with reported residency:
  - TX statewide: homicide **16.1%** nonresident victims; robbery 15.8%; agg assault 16.3%; sex offenses 21.2%.
  - IL statewide: homicide **16.3%**; robbery 20.4%; sex offenses 27.3%.
  - Chicago PD: homicide 13.2%, robbery 17.0%. Austin PD: robbery 16.6% (homicide n too small, 3/17 known-status).
  - Read: at least ~1/6 of homicide victims in these jurisdictions are absent from the residential population used as the per-capita denominator by shell-style analyses. 39–76% of residency fields are blank, so treat as a **lower bound**; the leak is real and FBI-coded.
- **TEST I3 (relationship structure per offense group)** — robbery 51% (TX) / 66% (Chicago) stranger; homicide 74% (TX) / 60% (Chicago) known-of-known; simple assault 88% / 79% known. The TEST G two-regime split (crowd-scaled volume crime vs resident-network lethal/domestic crime) is not an Austin artifact — it is the national relationship structure of NIBRS.

**Honest caveats (phase 4):** race is unknown/NA for ~27–40% of offender records — I1 conditions on known-race pairs, and selection could bias O/E either way; fixed-margin O/E is an adjacency approximation, not a full activity-matrix estimate; strong residential segregation mechanically generates homophily even under within-neighborhood random mixing — which is exactly our identification point (composition = geography/network proxy) but must not be over-read as individual-level homophily; residency unknown rates are high (lower bound); TX-2024 homicide city cells are small-n.

**Verdict (phase 4):** the "who" question does not rescue the shell denominators — it dissolves them. Cross-group crime is structurally rare (so per-capita shell rates misattribute contact-graph position to resident populations), the denominators leak ≥16% of homicide victims by FBI's own residency flag, and the volume/lethal regime split is national. Diogenes' 28x stands on three artifacts at once: presence (phase 1), category mixing (phase 2), and contaminated denominators (phase 4).

---

## Phase 5 addendum — review fixes, one retraction, and TEST I4 (2026-12-23)

Trigger: ChatGPT adversarial review (docs/reviews/packet-AH-2026-12-23.md) flagged (a) sparse-outcome compression in TEST G, (b) ACS income sentinels in shell assignment, (c) VIOLENT definition mismatch, (d) multiplicity in H4. All addressed; `scripts/fix_review.py` → `docs/review_fixes_2026-12-23.txt`.

**SHELLS-FIX.** ACS B19013 sentinel (-666,666,666) hit 47 BGs (21 of 84 in the S2 shell) and entered assignment; valid-only metro median = $97,115. 36/648 BGs reassigned; 27 income-unknown BGs bucketed separately (they are very-high-presence micro-BGs: 454 svc/1k). Corrected shells — S1 suburban: 387 BGs, 659k pop, crime 33.8/1k, svc 183.0/1k, risk/call 0.184, within-slope 1.00; S2 rural/small-town poverty: 72 BGs, 117k, 53.2/1k, 272.3/1k, 0.195, 1.04; S3 dense core: 162 BGs, 277k, 43.4/1k, 196.1/1k, 0.221, 1.01. The core replication (within-shell slopes ≈ 1) is untouched; the between-shell risk/call spread shrinks to 0.18–0.22.

**VIOLENT-FIX.** Committed `austin_bg_test.json` viol aggregates = {..., Homicide, **Intimidation**, Weapons} WITHOUT Arson (verified: 0/648 mismatch vs 443 with Arson). The fetcher's stale definition was wrong, not the data; fetch_austin.py corrected. TEST C etc. unchanged.

**TEST-G RETRACTION + FIX (the big one).** Ratio-of-+0.5-offset slopes compress toward zero when counts are sparse (a zero-count BG contributes the same log(0.5) regardless of presence). Quasi-Poisson count model, per-resident framing `log E[count] = log pop + b0 + s·log(presence per 1k residents)`, dispersion-inflated SEs, Bonferroni z=2.86:

  Child Abuse +0.75(0.06) · Homicide **+1.02(0.16)** · Weapons **+1.11(0.08)** · Arson +1.20(0.13) · Robbery +1.19(0.04) · Sex Crimes +1.21(0.03) · Theft +1.14(0.03) · Simple Assault +0.94(0.02) · Shoot/Stab +0.80(0.04) · Auto Theft +0.85(0.02) · Trespassing +1.39(0.02) · Prostitution +0.43(0.56, n=3, ns)

The claim "homicide/weapons/child-abuse/arson do not scale with presence" is **withdrawn** — it was a sparse-data artifact. Nearly all categories scale ≈0.6–1.4 with presence per resident; the flat-slope tail that carried the "resident-network lethal crime" reading is gone at the Austin city level. What survives, from NIBRS directly, is the *relationship/geometry* regime split (TEST I3: homicide 60–74% known vs robbery 51–66% stranger) plus TEST I1/I4 below — the regime split is real in the contact graph, not in the slope table.

**TEST-H4-FIX (bootstrap + Bonferroni).** %black coefficient per category (presence+income controlled), BG bootstrap B=300, 95% CI, Bonferroni over 19 categories: Child Abuse +0.011 [+0.006,+0.016] SIG · Simple Assault +0.010 [+0.006,+0.014] SIG · Weapons +0.005 [+0.001,+0.009] SIG · Homicide +0.004 [+0.001,+0.006] SIG · Prostitution +0.000 ns · Theft -0.001 [-0.007,+0.004] ns. Individual coefficients survive multiplicity correction; **but direct difference tests are weak** (Homicide−Theft CI [-0.001,+0.011] ns; Weapons−SimpleAssault CI [-0.011,+0.000] ns) — "category-selective" should be stated as directionally supported, not difference-significant.

**TEST I4 — folding LOCAL POPULATION composition into NIBRS (scripts/test_i4.py).** Victim/offender race shares vs ACS 2023 city population (B02001, alone-or-in-comb), and cross-race pair O/E vs population-random encounter (E[cross]=2·sW·sB):

  Austin (pop W 0.599 B 0.075): homicide victims B 0.200 (**×2.7 pop share**), offenders B 0.336 (×4.5); cross-pair O/E — homicide 2.97, robbery **4.86**, agg-assault 2.42.
  Chicago (pop W 0.390 B 0.284): homicide victims B 0.755 (×2.7), offenders B 0.781 (×2.75); cross-pair O/E — homicide **0.45**, robbery **2.30**, agg-assault 1.07.

Read: two different things get averaged together in shell charts. (1) *Who gets involved* is skewed relative to residents (both cities' homicide involvement is ~2.7× Black share of population — a selection/policing-skewed quantity, not a mixing statement). (2) *Who meets whom* is category-specific: expressive violence is homophilous (Chicago homicide cross-pair 0.45× population-random), predatory robbery is heterophilous (offenders hunt across group lines where victims/congregation are, O/E 2.3–4.9). TEST I1's fixed-margin O/E (all cross-pairs <1) conditions on the involved marginals and so hides (1); I4 vs population shares exposes both. The network object is confirmed with a finer shape: expressive violence runs inside the known network; acquisitive violence crosses group lines into crowd space.

**Net effect on the rebuttal (corrected):** the shell denominators fail for (i) presence/exposure (phase 1 — now even more broadly, since nearly ALL categories scale with presence), (ii) category mixing (phase 2 — softened: not "lethal doesn't scale" but "lethal is relationship-structured"), (iii) contaminated per-capita denominators, ≥16% nonresident homicide victims (phase 4). Race composition residuals survive multiplicity correction and read as contact-network adjacency (I1+I4), not population propensity. The strongest single sentence is now: **crime counts scale with who is physically there, not with who is registered as living there.**

---

## Phase 6 addendum — TEST I5: the over-policing monitor (2026-12-23)

Question (from thread): are the I4 involvement skews an artifact of over-policing? Fold in stop-level enforcement data as a separate layer.

**Data.** Long Beach RIPA 2024 microdata, data.longbeach.gov ODS portal (`police-stop-data-ripa-copy`), 8,286 stops, per-stop perceived race + reason + search/detain/arrest/contraband flags (`scripts/lb_ripa.py` → `lb_ripa_agg.py`). Population base = ACS 2023 B03002 (Hispanic split out, matching RIPA categories; verified against the rendered data.census.gov table — G2023 layout puts the NOT-HISPANIC block at cells 002–011, Hispanic at 012–021). LA and Chicago stop microdata endpoints (data.lacity.org bwdf-y5fe; data.cityofchicago.org cw86-y2m7) are sunset/410 — LB is the pilot.

**TEST I5 — stop share vs resident share (`scripts/lb_ripa_i5.py`):**

| race | pop share | stop share | skew | detain% | search% | hit/search% |
| Hispanic/Latine | 43.4% | 43.3% | **1.00x** | 30.4 | 15.7 | 21.1 |
| Black | 11.5% | 23.7% | **2.06x** | 37.7 | 22.9 | 25.2 |
| White | 27.2% | 19.7% | 0.72x | 27.7 | 15.4 | 20.7 |
| Asian | 12.5% | 5.9% | 0.47x | 17.0 | 7.4 | 25.0 |
| Two+ | 4.1% | 4.0% | 0.99x | 15.5 | 9.0 | 20.0 |

77.4% of stops are traffic-violation-initiated. ME/SA row omitted (pop proxy unstable, n=206).

**Fold-in read (three findings):**
1. **The I4 offender skew is bounded below by the stop pipeline.** LB Black stop skew 2.06x vs NIBRS known-offender skew 2.35x (agg assault) / 3.32x (robbery) / 2.86x (homicide, n=38). Same order of magnitude — arrest-recorded "who offends" inherits "who gets stopped." Known-offender counts must be read as enforcement-contact-conditioned, not raw involvement. (Victim-side skews are less pipeline-bound: LB robbery victim B skew 0.9x — victims are found through reporting, not searches.)
2. **Yield parity → excess contact is not yield-justified.** Hit-rate-per-search is nearly equal across races (Black 25.2, Asian 25.0, Hisp 21.1, White 20.7) while Black search rate (22.9% of stops) runs 1.5x White (15.4%). Extra searches recover contraband at the same rate: textbook over-policing signature. Asian cells are the mirror: 0.47x stop skew but 25% yield = under-searched per yield.
3. **Stops also track presence, not residents.** Hispanic stop share = exactly resident share (1.00x) in a city with a large daytime workforce (port, CSULB, downtown employment). If Hispanic daytime presence exceeds 43%, stop-parity-vs-residents is under-stopping per person present — the stolen-base denominator leak applies to enforcement counts too.

**Honest limits:** RIPA race is officer-perceived, self-reported ACS is not; ACS 2023 changed race reporting (alone shares down, Two+ up); LB homicide NIBRS cells n=38; one city pilot; stops ≠ per-capita stop *rate* (denominator = residents not present persons).

**Net effect on the rebuttal:** over-policing is real and measurable in LB (finding 2), and it contaminates the known-offender race marginals that shell-denominator charts silently rely on (finding 1) — but it does not rescue the per-resident framing: the enforcement counts themselves leak residents-vs-present (finding 3). The two critiques compose rather than cancel: crime data reflects who is stopped, and stop data reflects who is there.

### TEST I6 — over-policing counterfactuals (`scripts/lb_ripa_i6.py`, 2026-12-23)

Question: if Black people were stopped at the same per-capita rate as White (or vice versa), how much do the recorded-crime numbers actually move?

Per-capita stop rates (residents): White 13.0/1k, Black 37.2/1k → **2.85x contact-rate gap** (larger than the 2.06x stop-share skew once population share is the denominator).

**CF-A (everyone at White stop rate):** city-wide stops −26%; Black stops 1,960→687, Black stop-arrests 226→79 (−65%), Black contraband seizures 113→40. Asian contact rises (487→746; Asians are the most under-stopped group relative to their 25% search yield).
**CF-B (White at Black rate, mirror):** White stops 1,629→4,650, White stop-arrests 110→314, White seizures 52→148 — "White crime" more than triples at the contact stage with zero change in behavior.

**Answer to "does it drive anything?" — decomposed:**
1. **Contact-stage ledger: yes, hugely.** Possession/seizure records are allocation of contact, not discovery of difference: per-search hit rates are near-equal (21–25%) so moving contact moves records ~1:1 and total seizures barely change (299→196 in CF-A because contact shrinks, not because yield differs). Equal-yield + skewed-contact = the over-policing signature.
2. **Violent-crime marginals: no.** Traffic-violation-reason arrests are only 15% of stop-arrests (33/226 Black) and only half of those involved a seizure; these are possession/traffic/warrant records, not robbery/assault offender records. NIBRS LB known-offender Black shares (robbery 58%, agg assault 41%, homicide 50%) sit FAR above the Black stop share (23.7%): the stop pipeline cannot manufacture the violent-offender marginals. They are conditioned on investigation clearance, which stop data does not touch.
3. So the two contested numbers answer differently: **drug/possession crime rates are substantially an enforcement-allocation artifact; violent-offender race marginals are not** (still contaminated by clearance, not by stop volume).

**Caveats:** CF holds conditional-on-stop behavior fixed — over-policed contacts are on average lower-suspicion, so CF-A arrest drop is an upper bound on true reduction. I5 skews use ACS-2023 B03002 non-Hispanic base (Black 11.5%); I4 uses 2020-census single-race base (17.5%) — share-vs-share comparisons above are base-consistent, skew-vs-skew across tests are not. Georgia: **no public stop data exists** — the 2021 End Racial Profiling Act (O.C.G.A. 35-11) requires collection to the AG with annual reports, but no agency-level dataset has ever been published (checked AG site, GBJS, GBI, Atlanta OCOA — all dead ends); GA-2024 NIBRS remains usable for I4-style tests only.

---

## ERRATUM 2026-12-23 — external adversarial review (ChatGPT, packet II) + verified fixes

Full review archived: docs/reviews/chatgpt-review-packet-I-2026-12-23.md. Verdict: REWORK. All flagged implementation errors were independently reproduced from our raw data before fixing. Regenerated artifacts: test_I_results.json, test_I4_results.json, test_I5_results.json, test_I6_results.json.

1. **I5 search-yield numerator bug (parity WITHDRAWN).** Aggregation incremented the contraband counter independently of `was_searched`; 72/300 (24%) evidence-positive stops had NO recorded search. Correct P(evidence|searched): Black 21.9%, White 13.5%, Hispanic 14.5%, Asian 19.4% — Black-to-White ratio 1.62 (95% CI on difference ~ +2.6 to +14.0 pp, unadjusted, no officer clustering). The former "near-equal yield + skewed contact" over-policing signature is FALSE as stated. What survives: Black search RATE 1.5x White overall and **2.64x within traffic-violation stops** (8.88% vs 3.36% in vehicular traffic stops; n small on the White side). Evidence categories unaggregated in this extract → rename "hit" to "evidence-positive". Yield parity or excess both fail to identify decision thresholds: infra-marginality problem; next tests I5a (logit on discretionary traffic searches), I5b (hierarchical threshold model — under-identified without pooling), I5c (veil-of-darkness).
2. **I2 residency percentages were complete-case, not lower bounds (WITHDRAWN).** Bounds now in test_I_results.json: TX homicide 9.2–45.8% nonresident, IL 11.3–37.7%, Chicago 11.5–24.5%, Austin 1.5–78.5%. The "leaks >=1/6 of homicide victims" claim is unsupported (observed LB ~1/10 TX). FBI residency field is optional and incident-locality-based; visitor victims also do not establish visitor OFFENDING, and inward flow I never nets against outward flow O (occurrence minus residence count = I−O). Gamma-sensitivity analysis queued.
3. **Offense mapping errors (regenerated I1–I4).** 220 (Burglary/B&E) had been in AGG_ASSAULT; 23C (Shoplifting) labeled BURGLARY; 09B negligent manslaughter inside homicide; 360 (failure to register) inside SEX; 11D missing. Fixed in run_nibrs.py. Regenerated (fixed margins): TX homicide WW 1.51 BB 1.73, cross 0.48/0.29; Chicago PD homicide WW 3.42 BB 1.21, cross 0.32/0.24. Directionally same conclusion, magnitudes changed.
4. **I4 offender marginals are victim-link endpoints.** Unique-offender and link-endpoint marginals now both reported — delta is small in practice (<1.5pp everywhere). W/B cross-pair O/E recomputed against expectation CONDITIONAL on the pair being W or B: Austin robbery heterophily 2.21 (not 4.86), Chicago homicide homophily 0.21, LB robbery 1.47. Fixed-margin check: Austin robbery W/B crossing is 9% BELOW fixed-margin independence — population-benchmark "excess crossing" and case-margin "reduced crossing" coexist; population O/E alone cannot establish heterophilous motive.
5. **"Known offender" != cleared.** FBI classifies offender race from victim/witness DESCRIPTIONS without identification or arrest. Remove "offender marginal necessarily conditioned on clearance". New planned test I6b/cleared-stratified: compare offender-description composition in uncleared vs arrest-cleared incidents from the same extracts — highest-value next test.
6. **Georgia mandate claim WITHDRAWN.** The Georgia End Racial Profiling Act (HB 17, 2021-22) DIED IN COMMITTEE — there is no O.C.G.A. 35-11 collection mandate. Defensible negative: our search found no statewide agency-level stop dataset. Better next sources: Stanford Open Policing Project (standardized multi-jurisdiction stop CSVs), NYPD SQF microdata, CA DOJ RIPA/OpenJustice (with provenance check: CA DOJ disclosed vendor-corrupted 2022–24 stop-result submissions statewide).
7. **I6 policy interpretation narrowed (KEY FINDING).** Same contact-parity volume, different removal order → radically different arrests: CF-A proportional 226→79 vs CF-A2 traffic-first 226→196 (k-sweep 0→1 in test_I6_results.json). The counterfactuals are legitimate ACCOUNTING decompositions; the policy effect is unidentified. "CF-A is an upper bound" requires a monotonicity assumption — withdrawn. Seizures CF-A 299→196 is −34%, not "barely change".
8. **Composed-thesis status.** Three mechanisms (presence leak, contact structure, enforcement allocation) remain individually supported but do not multiply into a quantitative account of the 28x shell contrast; strongest enforcement evidence concerns traffic stops, not the homicide numerator. Defensible headline: recorded crime stats are outputs of a multistage observation process; the 28x artifact claim awaits residence-based replication (P3) and NCVS triangulation (ICPSR 39272 public-use file; BJS precedent comparing victim-reported offender demographics vs arrest demographics).
