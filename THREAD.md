THREAD.md — X thread, paste order. Attach category_regimes.png to tweet 5 and stolen_base_test.png to tweet 3.

1/
The shell-chart crime debate has one test hiding inside it, and nobody ran it. We did, on public data, at census-block-group resolution, in an hour. The ~28x "risk difference" between shells is mostly a census of bodies — and after correcting our own stats, that's true for nearly EVERY crime category, homicide included. Thread.

2/
Method: the stolen-base estimator (Sherman et al.). Non-crime police demand — disturbances, welfare checks, alarms, suspicious-person, crashes, lost property — is generated in proportion to how many people are around. It's a presence census built from the same CAD system as the crime counts.

3/
Austin 2024 full 911 CAD: every call geocoded to a block group, 19 crime categories vs 14 service categories, 648 block groups, 1.08M residents, ACS-matched. Crime-per-resident vs presence-per-resident: log-log slope 1.02, correlation 0.92, R² 0.84. Crime scales ONE-FOR-ONE with bodies. [fig1]

4/
Split the metro at the presence median: crime-per-resident ratio 5.3x, violent 5.2x — stolen-base ratio 5.5x. The risk ratio IS the crowd ratio. Per person actually present, violent exposure in the high-presence half is slightly LOWER. Quintile extremes: crime 27.5x vs presence 16.3x — real hot-spot concentration survives only at the tails.

5/
Then we audited ourselves. Our first pass regressed log-ratios with a +0.5 pseudo-count and claimed homicide "doesn't scale with crowds" (slope 0.06). That was a statistics artifact — the offset compresses slopes for sparse crimes. Redone as a proper quasi-Poisson count model: homicide 1.02 ± 0.16, weapons 1.11, theft 1.14, robbery 1.19, child abuse 0.75. Nearly everything scales ~1 with presence. [fig2]

6/
So the exposure story is STRONGER than we first claimed: murder in Austin scales one-for-one with who is physically around, not with who sleeps there. The shell chart borrows credibility from a real signal, but the signal isn't "resident violence" — it's presence everywhere.

7/
Same holds inside the day: across 12,921 block-group × hour cells crime scales with presence at slope 0.86. Citywide, crime per encounter is flat 0.17–0.25 all day, 1.3x peak at 2am. Night doesn't multiply criminality per encounter — it relocates encounters.

8/
The unit error: a census block group is a sleep container. Crime happens where you ARE, not where you sleep. The right object is a flow matrix — incident location × victim residence — and every shell rate is just a marginal of it. Rates divide by the wrong population and the mismatch IS the signal.

9/
What DOES split crime is relationship structure, measured in FBI NIBRS microdata: homicide is 60–74% known-acquaintance and homophilous (Chicago cross-race O/E 0.45); robbery is stranger-across-groups (O/E 2.3–4.9). Expressive violence runs inside the known network; predatory violence hunts across group lines into crowd space. Same exposure scaling, different contact graph.

10/
Data and method are fully public — Socrata CAD + keyless Census API, no FOIA, no keys. Tables and figures below. Working on replication: Rust Belt metros with the actual 28x spread, victim-residence flow matrices, LEHD daytime-population validation. Numbers first, shells later.
