# Take audit — @Marcel4Congress (X, 2026-12-28)

Source: https://x.com/marcel4congress/status/2137547317418869061 (visible-only capture, full text archived in thread + `~/.browserclaw` session).
Claim set: (1) "Murder is rare, just 1% of all crimes"; (2) "<1% of the black population commits any violent crime in a given year"; (3) discourse-symmetry argument: if rarity silences discussion of white-perpetrated rape/burglary/familicide, it must symmetrically silence "black violence" framing. Rebuttal card (@iubkelley01): "black murder rate being as high as it is" is worth discussing.

## Pairing against committed lane data (NIBRS TX/IL 2024 microdata, ACS latest B03002 via Census Reporter — api.census.gov now key-gated as of 2026-12-30)

- **(1) Wrong on magnitude, right on rarity.** Committed TX extract: homicide = 1,614 / 624,946 recorded NIBRS offenses = **0.26%** (IL: 718/265,541 = 0.27%). Marcel's "1%" overstates ~4×; rarity itself is confirmed.
- **(2) Survives, roughly.** TX statewide 2024: violent-crime incidents (09A + 11* + 12* + 13A) = 112,888; unique offenders 139,983; unique Black-race offenders **50,472** vs Black-alone population 3,862,943 (3,748,137 non-Hisp + 114,806 Hisp, latest ACS B03002) = **1.31%/yr** appearing as a violent-crime *suspect record* (1.56% if unknown-race offenders follow the known mix; offender_ids are per-incident so person-level rate is lower). His "<1%" is borderline at the record level and plausible at the behavior level — records over-count suspect contact (see (3)).
- **(3) Empirically supported — this is the lane's core result restated.** Offender skew vs victim skew in I4: Austin homicide victim skew 2.05 but offender skew **3.44**; Austin robbery victim 1.41 vs offender **4.84**; the victim side (homicide reporting ≈ complete) says the true between-group gap in homicide is ~2×, the record's offender side says 3.4-4.8× — the excess is pipeline, matching LB contact-stage evidence (stop rate 2.85× per-capita; CF-A contact parity → Black arrest records −65%; CF-B2 White contact parity → White arrests +30%). White offending under-records at the contact stage exactly as Marcel's symmetry argument implies.
- **But the rebuttal also survives.** The ~2× homicide *victimization* gap is the part that is NOT an artifact (reporting near-complete). Rarity ≠ unimportance: 0.26% of the record, but real, concentrated loss.
- **Net verdict:** take is DIRECTIONALLY CONSISTENT with our data: rarity real (his numbers imprecise), discourse asymmetry partly manufactured by the observation pipeline (our strongest, most quantified claim), but must not be extended to erase the ~2× real homicide victimization gap. The two positions are compatible: rare, genuinely high victimization, AND a ledger that inflates the between-group delta 1.7–3.4× on the offender margin.

## Addendum 2026-12-30 — user rebuttal test: "actual number of murders by that ~1%, and the racial breakdown"

Computed from committed TX-2024 microdata (09A incidents; unique offender_ids; ACS latest B03002):
- TX 2024: **1,512 homicide incidents**; unique homicide suspects 2,121 → **Black 881 (49.5%)**, White 898 (50.5%) of known-race suspects. Victims by race: Black 835, White 1,115 (race known).
- TX population shares (Black-alone incl. Hisp): Black **20.7%**, White 79.3%.
- Per-100k homicide-suspect rates: **Black 22.8 vs White 6.1 = 3.8×**. Rarity is real (0.023%/yr Black, 0.006%/yr White) but the per-capita ratio is ~4×.
- Skew test: homicide **victim skew 2.07** vs **offender skew 2.39** — near-match, unlike robbery (1.41 vs 4.84). Per our framework, the homicide margin is the LEAST pipeline-contaminated (near-complete reporting + high clearance), so the 3.8× homicide ratio is the number both sides may argue from; robbery-type ratios are not.
- Chicago I4: offender B 78.3% vs pop 37.6% (skew 2.08); victim B 74.8% (skew 1.99) — same victim/offender concordance. Austin: 3.44 vs 2.05 victim (small-n offender side drifts up).
- Cross-race structure (I1 O/E): homicides overwhelmingly intraracial (within-group O/E 1.2–3.4, cross 0.2–0.6) — the "1%" mainly kills inside its own community (835 Black homicide victims TX 2024).
- Verdict update: the rebuttal is quantitatively strong specifically for homicide, and our pipeline caveat does NOT weaken it there — concordance of victim and offender skews is the internal-consistency check.

