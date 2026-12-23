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

- TEST G (per-category slope on stolen base, n=644): two-regime gradient. Presence-scaled: Theft 1.01, Simple Assault 1.01, Auto Theft 0.91, Sex Crimes 0.93, Shoot/Stab 0.89, Prop Dmg 0.89, Drugs 0.81, Robbery 0.76. Resident-scaled: Child Abuse 0.31, Weapons 0.19, Arson 0.10, **Homicide 0.06**, Prostitution 0.00. Volume crime = crowds; lethal/domestic = resident networks. Falsification control passes (DV-family doesn't scale with presence).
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
- **Interpretation (honest):** composition is not an independent driver of the aggregate per-capita spread — presence carries it. The residual composition signal is category-selective and lands exactly on the resident-scaled violent tail from TEST G: a **place/network effect** (segregated contact geometry), not a property of "the people in the shell." A composition coefficient estimated from residential aggregates cannot distinguish "who lives here" from "which encounter networks touch here" — that identification needs victim/suspect residence × incident location (NIBRS), phase 4.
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
