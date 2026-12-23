"""fetch_austin.py — reference fetcher: pulls the raw inputs into data/ (stdlib only, keyless).

Sources:
  CAD:   https://data.austintexas.gov  Socrata dataset e687-fx2y (APD 911 Calls for Service 2023-2026)
  ACS:   https://data.census.gov/api/access/data/table (keyless; api.census.gov requires a key)
  Area:  Socrata dwa9-qvcr (Census Block Group boundaries, aland)

Writes data/austin_cfs_2024.json, austin_hourly.json, austin_bg_test.json,
      austin_bg_attrs.json, austin_bg_shells.json
Requires network; run from repo root. Counts/categories per METHOD.md.
"""
import json, urllib.request, urllib.parse, os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(ROOT, 'data', f)

CRIME = ['Auto Theft','Simple Assault','Aggravated Assault','Shoot/Stab','Theft','Burglary','Robbery',
         'Sex Crimes','Homicide','Arson','Weapons/Firearms Violations','Intimidation','Drugs','DUI/DWI',
         'Property Damage/Vandalism','Fraud/Forgery','Prostitution','Viol PO/Bond','Child Abuse/Neglect']
VIOLENT = {'Simple Assault','Aggravated Assault','Shoot/Stab','Robbery','Sex Crimes','Homicide','Intimidation','Weapons/Firearms Violations'}  # Intimidation in, Arson out (property) — matches committed austin_bg_test.json (verified 12-23)
SERVICE = ['Disturbance','Welfare Check','Alarms','Suspicious Things','Crashes','Traffic Stop/Hazard',
           'Assistance','Missing Persons/Kidnapping','Animal Related','Deceased/Injured','Lost/Found Property',
           'Administrative','Trespassing','Disorderly Conduct']
COUNTIES = ['48453', '48491', '48209']  # Travis, Hays, Williamson

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=180).read())

def cad_group(group, inlist):
    where = ("response_datetime between '2024-01-01T00:00:00' and '2025-01-01T00:00:00'"
             " and final_problem_category in (" + ','.join("'%s'" % c for c in inlist) + ")")
    params = {'$select': group + ',count(*) as n', '$group': group, '$where': where, '$limit': '40000'}
    return get('https://data.austintexas.gov/resource/e687-fx2y.json?' + urllib.parse.urlencode(params))

# 1. grouped CAD: block group x category
rows = []
for grp in ['blkgpnm,geoid,final_problem_category']:
    rows = cad_group(grp, CRIME + SERVICE)
json.dump(rows, open(D('austin_cfs_2024.json'), 'w'))

# 2. block group x hour (crime and service separately)
json.dump({'crime': cad_group('blkgpnm,response_hour', CRIME),
           'service': cad_group('blkgpnm,response_hour', SERVICE)},
          open(D('austin_hourly.json'), 'w'))

# 3. ACS population + income by BG (keyless endpoint)
def acs(table, county):
    j = get('https://data.census.gov/api/access/data/table?id=ACSDT5Y2023.%s&g=050XX00US%s%%241500000' % (table, county))
    dat = j['response']['data']; hdr = dat[0]
    gi, ei = hdr.index('GEO_ID'), hdr.index(table + '_001E')
    return {r[gi].replace('1500000US', ''): int(r[ei]) for r in dat[1:] if r[ei] not in (None, '')}
pop, inc = {}, {}
for c in COUNTIES:
    pop.update(acs('B01003', c)); inc.update(acs('B19013', c))

# 4. land area
land, off = {}, 0
while True:
    part = get('https://data.austintexas.gov/resource/dwa9-qvcr.json?$select=geoid,aland&$limit=2000&$offset=%d' % off)
    for r in part: land[r['geoid']] = int(r['aland'])
    if len(part) < 2000: break
    off += 2000
json.dump({'inc': inc, 'land': land}, open(D('austin_bg_attrs.json'), 'w'))

# 5. assemble BG table
agg = defaultdict(lambda: [0, 0, 0])  # crime, svc, viol
for rec in rows:
    g = rec.get('geoid')
    if not g: continue
    c = rec['final_problem_category']; n = int(rec['n'])
    if c in CRIME:
        agg[g][0] += n
        if c in VIOLENT: agg[g][2] += n
    if c in SERVICE: agg[g][1] += n
table = []
for g, (crim, svc, viol) in agg.items():
    p = pop.get(g, 0)
    if p >= 300 and crim + svc >= 5:
        table.append([g, p, crim, svc, viol, crim*1000/p, svc*1000/p, viol*1000/p])
json.dump(table, open(D('austin_bg_test.json'), 'w'))

# 6. shell classification (density tertile + income vs metro median)
dens = sorted(p/max(land.get(g, 1), 1)*1e6 for g, p in pop.items())
p50, p75 = dens[len(dens)//2], dens[int(len(dens)*.75)]
fin = sorted(v for v in inc.values() if v); med = fin[len(fin)//2]
shells = []
for x in table:
    g = x[0]; d = x[1]/max(land.get(g, 1), 1)*1e6; i = inc.get(g)
    s = 'S3 dense core' if d >= p75 else ('S2 rural/small-town poverty' if d < p50 and i and i < 0.8*med else 'S1 suburban')
    shells.append(x + [d, i, s])
json.dump(shells, open(D('austin_bg_shells.json'), 'w'))
print('wrote data/: %d BG rows, %d with shells' % (len(table), len(shells)))
