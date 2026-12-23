#!/usr/bin/env python3
"""TEST-I6: over-policing counterfactuals on Long Beach RIPA 2024 stop microdata.

Question (thread 2026-12-23): if Black drivers were stopped at the same per-capita
rate as White (or vice versa), how much would the recorded 'crime' numbers move?

Design:
  - per-capita stop rate by race = stops / ACS-2023 B03002 residents.
  - CF-A: equalize every race to the WHITE per-capita stop rate.
  - CF-B: raise White to the BLACK per-capita stop rate (mirror).
  - Hold behavior conditional on a stop fixed (search rate, hit-per-search,
    arrest-per-stop stay race-specific) -- the counterfactual changes only WHO
    is contacted. This isolates the contact-volume effect from the conduct effect.
  - Decompose arrests by stop reason: 'Traffic Violation'-reason stops that end
    in arrest are search-driven (a traffic stop that finds contraband);
    reasonable-suspicion / PC / warrant stops are active-crime responses.
  - Contraband events = stops with num_contrabands_or_evidences > 0.

Interpretation guard: this quantifies the inflation of the CONTACT-stage crime
ledger (possession/seizure records). It does NOT rescale NIBRS violent-offender
records, which mostly arrive via victim reports, not traffic stops.
"""
import json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data', 'fbi', 'lb_ripa_2024.json')
I5 = os.path.join(ROOT, 'data', 'fbi', 'test_I5_results.json')
OUT = os.path.join(ROOT, 'data', 'fbi', 'test_I6_results.json')

rows = json.load(open(RAW, encoding='utf-8'))
i5 = json.load(open(I5, encoding='utf-8'))

def norm(race):
    race = (race or '').split('(')[0].strip()
    m = {'Hispanic/Latine': 'Hispanic/Latine', 'Black/African American': 'Black',
         'White': 'White', 'Asian': 'Asian', 'Two or More Races': 'Two+',
         'Middle Eastern or South Asian': 'ME/SA', 'Pacific Islander': 'PI',
         'Unknown/Not Assessed': 'Unknown', 'Other': 'Other'}
    return m.get(race, race or 'Unknown')

pop = {norm(r['race']): r['pop'] for r in i5['rows']}

def reason_cat(r):
    if r == 'Traffic Violation':
        return 'traffic'
    if r == 'Reasonable Suspicion':
        return 'reas_susp'
    if r.startswith('Probable cause'):
        return 'prob_cause'
    return 'custodial_other'  # warrant, parole, 5150, truant, consensual

agg = collections.defaultdict(lambda: dict(
    stops=0, searched=0, seized=0, arrests=0, detained=0,
    stops_traffic=0, stops_nt=0,
    arr_traffic=0, arr_rs=0, arr_pc=0, arr_other=0,
    traffic_arr_seized=0, dur=0.0))
for x in rows:
    a = agg[norm(x['perceived_race_simplified'])]
    a['stops'] += 1
    searched = x['was_searched'] == 'Yes'
    seized = int(x['num_contrabands_or_evidences'] or 0) > 0
    arrested = x['stop_resulted_in_arrest'] == 'Yes'
    if searched: a['searched'] += 1
    if seized: a['seized'] += 1
    if x['was_detained'] == 'Yes': a['detained'] += 1
    cat = reason_cat(x['all_reason_for_stop'])
    a['stops_traffic' if cat == 'traffic' else 'stops_nt'] += 1
    if arrested:
        a['arrests'] += 1
        c = cat
        a[{'traffic': 'arr_traffic', 'reas_susp': 'arr_rs',
           'prob_cause': 'arr_pc', 'custodial_other': 'arr_other'}[c]] += 1
        if c == 'traffic' and searched and seized:
            a['traffic_arr_seized'] += 1
    a['dur'] += float(x['stopduration'] or 0)

MAIN = ['Hispanic/Latine', 'Black', 'White', 'Asian', 'Two+']
out = {'city': 'Long Beach', 'year': 2024, 'note':
       'CF holds conditional-on-stop behavior fixed; only contact volume changes.'}

tot_stops = sum(agg[r]['stops'] for r in agg)
tot_arr = sum(agg[r]['arrests'] for r in agg)
tot_seiz = sum(agg[r]['seized'] for r in agg)

rate = {r: agg[r]['stops'] / pop[r] for r in MAIN}
w_rate, b_rate = rate['White'], rate['Black']

def sensitivity(a, cf_a_stops, cf_b_stops):
    """Sensitivity per external review 2026-12-23: the counterfactual arrest
    effect depends on WHICH stops are removed/added, not just the volume."""
    arr_nt = a['arr_rs'] + a['arr_pc'] + a['arr_other']
    # CF-A2: traffic-first reduction — non-traffic (active-crime) contacts kept.
    tgt = cf_a_stops
    keep_nt = min(a['stops_nt'], tgt)
    rem = tgt - keep_nt
    cfA2 = (arr_nt * (keep_nt / a['stops_nt'] if a['stops_nt'] else 0)
            + a['arr_traffic'] * (rem / a['stops_traffic'] if a['stops_traffic'] else 0))
    # CF-B2: White expansion is all NEW traffic stops (observed traffic arr rate).
    cfB2 = (a['arrests'] + (cf_b_stops - a['stops'])
            * (a['arr_traffic'] / a['stops_traffic'] if a['stops_traffic'] else 0))
    # k-sweep: arrest yield of the marginal removed contact, relative to group average.
    removed = max(0, a['stops'] - cf_a_stops)
    ar = a['arrests'] / a['stops'] if a['stops'] else 0
    ksweep = {f'k{k:.2f}': round(a['arrests'] - removed * k * ar)
              for k in (0.0, 0.25, 0.50, 0.75, 1.00)}
    return dict(cfA2_arrests_trafficfirst=round(cfA2),
                cfB2_arrests_trafficonly=round(cfB2),
                cfA_marginal_yield_ksweep=ksweep)

res = []
for r in MAIN:
    a = agg[r]
    cf_a_stops = pop[r] * w_rate
    cf_b_stops = pop[r] * b_rate if r == 'White' else a['stops']
    e = dict(
        race=r, pop=pop[r], stops=a['stops'],
        stop_rate_per_1k=round(rate[r] * 1000, 3),
        arrests=a['arrests'], arrest_per_stop=round(a['arrests'] / a['stops'] * 100, 2),
        arr_traffic=a['arr_traffic'], arr_reas_susp=a['arr_rs'],
        arr_prob_cause=a['arr_pc'], arr_custodial_other=a['arr_other'],
        traffic_arrests_with_seizure=a['traffic_arr_seized'],
        searched=a['searched'], seized=a['seized'],
        cfA_stops=round(cf_a_stops), cfA_arrests=round(a['arrests'] / a['stops'] * cf_a_stops),
        cfA_seized=round(a['seized'] / a['stops'] * cf_a_stops),
        cfB_stops=round(cf_b_stops), cfB_arrests=round(a['arrests'] / a['stops'] * cf_b_stops),
        cfB_seized=round(a['seized'] / a['stops'] * cf_b_stops),
        stops_traffic=a['stops_traffic'], stops_nt=a['stops_nt'],
        **sensitivity(a, cf_a_stops, cf_b_stops),
    )
    res.append(e)

sums = {}
for k in ('stops', 'arrests', 'seized', 'cfA_stops', 'cfA_arrests', 'cfA_seized',
          'cfB_stops', 'cfB_arrests', 'cfB_seized'):
    sums[k] = round(sum(x[k] for x in res))
out['main5'] = res
out['totals_main5'] = sums
out['white_stop_rate_per_1k'] = round(w_rate * 1000, 3)
out['black_stop_rate_per_1k'] = round(b_rate * 1000, 3)

json.dump(out, open(OUT, 'w', encoding='utf-8'), indent=1)

# report
print(f"LB 2024 stop rates /1k residents: White {w_rate*1000:.1f}  Black {b_rate*1000:.1f}  "
      f"(Black/White = {b_rate/w_rate:.2f})")
print()
hdr = f"{'race':16s}{'stops':>7}{'arr':>6}{'arr/stop%':>10}{'traffic-arr':>12}{'  of w/ seiz':>13}{'searched':>9}{'seized':>7}"
print(hdr)
for e in res:
    print(f"{e['race']:16s}{e['stops']:>7}{e['arrests']:>6}{e['arrest_per_stop']:>10}"
          f"{e['arr_traffic']:>12}{e['traffic_arrests_with_seizure']:>13}{e['searched']:>9}{e['seized']:>7}")
print()
print('COUNTERFACTUAL A: everyone stopped at White per-capita rate')
s = sums
print(f"  total stops {s['stops']} -> {s['cfA_stops']} ({(s['cfA_stops']/s['stops']-1)*100:+.1f}%)")
print(f"  total arrests {s['arrests']} -> {s['cfA_arrests']} | total seizures {s['seized']} -> {s['cfA_seized']}")
for e in res:
    if e['race'] in ('Black', 'White', 'Asian'):
        print(f"  {e['race']}: stops {e['stops']} -> {e['cfA_stops']}, arrests {e['arrests']} -> {e['cfA_arrests']}, "
              f"seized {e['seized']} -> {e['cfA_seized']}")
print()
print('COUNTERFACTUAL B: White stopped at Black per-capita rate (mirror)')
print(f"  total stops {s['stops']} -> {s['cfB_stops']}, arrests {s['arrests']} -> {s['cfB_arrests']}, "
      f"seized {s['seized']} -> {s['cfB_seized']}")
wb = next(e for e in res if e['race'] == 'White')
print(f"  White: stops {wb['stops']} -> {wb['cfB_stops']}, arrests {wb['arrests']} -> {wb['cfB_arrests']}, "
      f"seized {wb['seized']} -> {wb['cfB_seized']}")
print()
print('SENSITIVITY (which stops change matters — policy effect is NOT identified):')
for e in res:
    if e['race'] in ('Black', 'White'):
        print(f"  {e['race']}: CF-A proportional {e['cfA_arrests']} | CF-A2 traffic-first {e['cfA2_arrests_trafficfirst']}"
              f" | CF-B2 traffic-only-White {e['cfB2_arrests_trafficonly']} | ksweep {e['cfA_marginal_yield_ksweep']}")
print()
print(f"saved -> {OUT}")
