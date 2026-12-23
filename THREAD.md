THREAD.md — X thread, paste order. Attach category_regimes.png to tweet 5 and stolen_base_test.png to tweet 3.

1/
The shell-chart crime debate has one test hiding inside it, and nobody ran it. We did, on public data, at census-block-group resolution, in an hour. The ~28x "risk difference" between shells is mostly a census of bodies. But the decomposition found a real split — and it isn't the one the chart implies. Thread.

2/
Method: the stolen-base estimator (Sherman et al.). Non-crime police demand — disturbances, welfare checks, alarms, suspicious-person, crashes, lost property — is generated in proportion to how many people are around. It's a presence census built from the same CAD system as the crime counts.

3/
Austin 2024 full 911 CAD: every call geocoded to a block group, 19 crime categories vs 14 service categories, 648 block groups, 1.08M residents, ACS-matched. Crime-per-resident vs presence-per-resident: log-log slope 1.02, correlation 0.92, R² 0.84. Crime scales ONE-FOR-ONE with bodies. [fig1]

4/
Split the metro at the presence median: crime-per-resident ratio 5.3x, violent 5.2x — stolen-base ratio 5.5x. The risk ratio IS the crowd ratio. Per person actually present, violent exposure in the high-presence half is slightly LOWER. Quintile extremes: crime 27.5x vs presence 16.3x — real hot-spot concentration survives only at the tails.

5/
Then the result that matters. Regress each crime category separately on presence. They sort into two regimes: theft 1.01, simple assault 1.01, auto theft 0.91, robbery 0.76 — crowd-scaled. Homicide 0.06, weapons 0.19, arson 0.10, child abuse 0.31, prostitution 0.00 — resident-scaled, invisible to crowds. [fig2]

6/
Read that again: the categories that generate the scary urban-core per-capita numbers are the crowd-scaled ones. Homicide doesn't move with crowds AT ALL. So the shell chart borrows the credibility of a real, place-bound lethal signal to smuggle a denominator artifact.

7/
Same holds inside the day: across 12,921 block-group × hour cells crime scales with presence at slope 0.86. Citywide, crime per encounter is flat 0.17–0.25 all day, 1.3x peak at 2am. Night doesn't multiply criminality per encounter — it relocates encounters.

8/
The unit error: a census block group is a sleep container. Crime happens where you ARE, not where you sleep. The right object is a flow matrix — incident location × victim residence — and every shell rate is just a marginal of it. Rates divide by the wrong population and the mismatch IS the signal.

9/
So: presence-independent crimes (homicide, weapons, DV) are real and need their own map — that part of the shell argument points at something. Presence-scaled volume crime is geography, not sociology. Two phenomena; every shell chart adds them together and calls the sum a people difference.

10/
Data and method are fully public — Socrata CAD + keyless Census API, no FOIA, no keys. Tables and figures below. Working on replication: Rust Belt metros with the actual 28x spread, victim-residence flow matrices, LEHD daytime-population validation. Numbers first, shells later.
