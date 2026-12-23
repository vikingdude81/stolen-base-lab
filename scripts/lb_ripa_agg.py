import json, collections
rows = json.load(open('data/fbi/lb_ripa_2024.json'))
agg = collections.defaultdict(collections.Counter)
for r in rows:
    k = r['perceived_race_simplified'] or 'unknown'
    a = agg[k]; a['n'] += 1
    if r['was_searched'] == 'Yes': a['searched'] += 1
    if r['did_consent_for_person_search'] == 1: a['consent_person'] += 1
    if int(r['num_contrabands_or_evidences'] or 0) > 0:
        a['contraband'] += 1
        # ERRATUM 2026-12-23 (external review): evidence-positive stops without a
        # recorded search (24% of all evidence hits) must not sit in the
        # per-search yield numerator. Keep the joint counter separately.
        if r['was_searched'] == 'Yes': a['search_evidence'] += 1
        else: a['evidence_no_search'] += 1
    if r['stop_resulted_in_arrest'] == 'Yes': a['arrest'] += 1
    if r['was_detained'] == 'Yes': a['detained'] += 1
    if r['stop_type'] == 'Pedestrian': a['ped'] += 1
    a['dur'] += (r['stopduration'] or 0)
    rs = (r['all_reason_for_stop'] or 'unrecorded').split(',')[0].strip().lower()
    a['reason:' + rs] += 1
json.dump({k: dict(v) for k, v in agg.items()}, open('data/fbi/lb_ripa_2024_agg.json', 'w'), indent=1)
hdr = '%-32s %6s %7s %7s %7s %7s %7s %7s %6s' % ('race','n','srch%','cons%','hit%','arr%','det%','ped%','dur')
print(hdr)
tot = collections.Counter()
for v in agg.values(): tot.update(v)
for k in sorted(agg, key=lambda k: -agg[k]['n']):
    v = agg[k]; n = v['n']
    print('%-32s %6d %7.1f %7.1f %7.1f %7.1f %7.1f %7.1f %6.1f' % (k, n, 100*v['searched']/n, 100*v['consent_person']/n, 100*v['contraband']/n, 100*v['arrest']/n, 100*v['detained']/n, 100*v['ped']/n, v['dur']/n))
n = tot['n']
print('%-32s %6d %7.1f %7.1f %7.1f %7.1f %7.1f %7.1f %6.1f' % ('ALL', n, 100*tot['searched']/n, 100*tot['consent_person']/n, 100*tot['contraband']/n, 100*tot['arrest']/n, 100*tot['detained']/n, 100*tot['ped']/n, tot['dur']/n))
reasons = {k: v for k, v in tot.items() if k.startswith('reason:')}
print('reasons:', sorted(reasons.items(), key=lambda x: -x[1])[:8])
