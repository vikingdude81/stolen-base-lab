"""run_tests.py — reproduce every test in METHOD.md from data/*.json (stdlib only).

Usage: python scripts/run_tests.py   (from repo root)
Prints tests A-H + shell replication. Numbers should match METHOD.md.
"""
import json, math, os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: json.load(open(os.path.join(ROOT, 'data', f), encoding='utf-8'))

def ols(xs, ys):
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sst = sum((y-my)**2 for y in ys); b = sxy/sxx
    r2 = 1 - sum((y-(my+b*(x-mx)))**2 for x, y in zip(xs, ys))/sst
    return b, sxy/math.sqrt(sxx*sst), r2

rows = D('austin_bg_test.json')  # [geoid, pop, crime, svc, viol, crime/1k, svc/1k, viol/1k]
print('TEST A  crime-rate ~ stolen-base:')
b, r, r2 = ols([math.log(x[6]+.5) for x in rows], [math.log(x[5]+.5) for x in rows])
print('  slope %.2f corr %.2f R2 %.2f (n=%d)' % (b, r, r2, len(rows)))
print('TEST C  violent-rate ~ stolen-base:')
b, r, r2 = ols([math.log(x[6]+.5) for x in rows], [math.log(x[7]+.5) for x in rows])
print('  slope %.2f corr %.2f R2 %.2f' % (b, r, r2))

print('TEST B  bottom/top quintile by crime rate (per-BG mean rates):')
q = sorted(rows, key=lambda x: x[5]); k = len(q)//5
lo, hi = q[:k], q[-k:]
m = lambda g, i: sum(x[i] for x in g)/len(g)
print('  crime %.1fx  stolen-base %.1fx' % (m(hi,5)/m(lo,5), m(hi,6)/m(lo,6)))

print('TEST D  presence-median split (per-100k):')
med = sorted(x[6] for x in rows)[len(rows)//2]
g1 = [x for x in rows if x[6] < med]; g2 = [x for x in rows if x[6] >= med]
s = lambda g, i: sum(x[i] for x in g)*100000/sum(x[1] for x in g)
print('  crime %.1fx  violent %.1fx  stolen-base %.1fx' %
      (s(g2,2)/s(g1,2), s(g2,4)/s(g1,4), s(g2,3)/s(g1,3)))

print('TEST G  per-category slope on stolen base (crime>=10 svc BGs):')
cfs = D('austin_cfs_2024.json')
pop = {x[0]: x for x in rows}
cat = defaultdict(lambda: defaultdict(int))
for rec in cfs:
    g = rec.get('geoid')
    if g in pop: cat[rec['final_problem_category']][g] += int(rec['n'])
out = []
for c, per in cat.items():
    xs, ys = [], []
    for g, x in pop.items():
        if x[3] >= 10:
            xs.append(math.log(x[3]+.5)); ys.append(math.log(per.get(g, 0)+.5))
    if len(xs) >= 200:
        b, r, _ = ols(xs, ys); out.append((b, r, c))
for b, r, c in sorted(out):
    print('  %-28s slope %5.2f corr %5.2f' % (c, b, r))

print('TEST E/F  hourly:')
H = D('austin_hourly.json')
cc, sc = defaultdict(int), defaultdict(int)
for rec in H['crime']:
    if rec.get('blkgpnm'): cc[(rec['blkgpnm'], int(rec['response_hour']))] += int(rec['n'])
for rec in H['service']:
    if rec.get('blkgpnm'): sc[(rec['blkgpnm'], int(rec['response_hour']))] += int(rec['n'])
cells = [k for k in set(cc) | set(sc) if sc[k] >= 3]
b, r, r2 = ols([math.log(sc[k]+.5) for k in cells], [math.log(cc[k]+.5) for k in cells])
print('  E BGxhour cells n=%d: slope %.2f corr %.2f R2 %.2f' % (len(cells), b, r, r2))
pairs = []
for bg in {k[0] for k in cc}:
    N, Dy = [20,21,22,23,0,1], range(9,17)
    nc = sum(cc.get((bg,h),0) for h in N); dc = sum(cc.get((bg,h),0) for h in Dy)
    ns = sum(sc.get((bg,h),0) for h in N); ds = sum(sc.get((bg,h),0) for h in Dy)
    if dc >= 10 and ds >= 20 and ns >= 10:
        pairs.append((math.log((ns+.5)/(ds+.5)), math.log((nc+.5)/(dc+.5))))
b, r, _ = ols([p[0] for p in pairs], [p[1] for p in pairs])
print('  F night/day ratios n=%d: slope %.2f corr %.2f' % (len(pairs), b, r))

print('SHELLS:')
sh = D('austin_bg_shells.json')  # [g,p,crim,svc,viol,rc,rs,rv,dens,inc,shell]
agg = defaultdict(lambda: [0,0,0,0,0])
for x in sh:
    a = agg[x[10]]; a[0] += x[1]; a[1] += x[2]; a[2] += x[3]; a[3] += x[4]; a[4] += 1
for k in sorted(agg):
    a = agg[k]; P = a[0]
    print('  %-30s BGs %4d pop %6.0fk crime/1k %5.1f svc/1k %6.1f risk/call %.3f'
          % (k, a[4], P/1000, a[1]*1000/P, a[2]*1000/P, a[1]/a[2]))
    b, r, _ = ols([math.log(x[6]+.5) for x in sh if x[10] == k],
                  [math.log(x[5]+.5) for x in sh if x[10] == k])
    print('     within-shell slope %.2f corr %.2f' % (b, r))

print('TEST H  race composition, presence+income controlled (n=601):')
RACE = D('austin_bg_race.json')   # geoid -> {'001':tot,'002':white,'003':black,'005':asian,'007':two+,'hisp':hisp}
INC  = D('austin_bg_attrs.json')['inc']
def mreg(Xc, y):
    k = len(Xc[0])
    XtX = [[sum(Xc[i][a]*Xc[i][b] for i in range(len(Xc))) for b in range(k)] for a in range(k)]
    Xty = [sum(Xc[i][a]*y[i] for i in range(len(Xc))) for a in range(k)]
    M = [XtX[a]+[Xty[a]] for a in range(k)]
    for a in range(k):
        p = max(range(a,k), key=lambda r_: abs(M[r_][a])); M[a],M[p] = M[p],M[a]
        for r_ in range(a+1,k):
            f = M[r_][a]/M[a][a]
            for c_ in range(a,k+1): M[r_][c_] -= f*M[a][c_]
    beta = [0]*k
    for a in range(k-1,-1,-1):
        beta[a] = (M[a][k]-sum(M[a][c]*beta[c] for c in range(a+1,k)))/M[a][a]
    ybar = sum(y)/len(y); sst = sum((v-ybar)**2 for v in y)
    sse = sum((y[i]-sum(Xc[i][a]*beta[a] for a in range(k)))**2 for i in range(len(y)))
    return beta, 1-sse/sst
mp = {x[0]: x for x in rows if INC.get(x[0],0) > 10000 and RACE.get(x[0],{}).get('001',0) > 0}
Xc, y, h2 = [], [], []
for g, x in mp.items():
    t = RACE[g]['001']
    Xc.append([1, math.log(x[6]+.5), math.log(INC[g]), 100*RACE[g]['003']/t, 100*RACE[g].get('hisp',0)/t])
    y.append(math.log(x[5]+.5)); h2.append(math.log(x[5]+.5)-math.log(x[6]+.5))
b, r2 = mreg(Xc, y)
print('  H1 log crime-rate ~ log presence %+.3f  %%black %+0.3f  %%hisp %+0.3f  log income %+0.3f  (R2=%.2f)' % (b[1],b[3],b[4],b[2],r2))
b0, r20 = mreg([[1,d[1]] for d in Xc], y)
print('  presence-only baseline R2=%.2f' % r20)
b2, r22 = mreg([[d[0],d[2],d[3],d[4]] for d in Xc], h2)
print('  H2 log risk-per-encounter ~ log income %+0.3f %%black %+0.3f %%hisp %+0.3f (R2=%.2f)' % (b2[1],b2[2],b2[3],r22))
SERVICE = {'Disturbance','Welfare Check','Alarms','Suspicious Things','Crashes','Traffic Stop/Hazard',
 'Assistance','Missing Persons/Kidnapping','Animal Related','Deceased/Injured','Lost/Found Property',
 'Administrative','Trespassing','Disorderly Conduct','Other','missing','Person Stop/FO'}
print('  H4 per-category %%black coef (presence+income controlled), extremes:')
res = []
for c, per in cat.items():
    if c in SERVICE: continue
    X, Y = [], []
    for g, x in mp.items():
        t = RACE[g]['001']
        X.append([1, math.log(x[3]+.5), math.log(INC[g]), 100*RACE[g]['003']/t, 100*RACE[g].get('hisp',0)/t])
        Y.append(math.log(per.get(g,0)+.5))
    bb, _ = mreg(X, Y); res.append((bb[3], c))
res.sort(reverse=True)
for bb, c in res[:4]: print('    %-26s %+0.3f' % (c, bb))
for bb, c in res[-4:]: print('    %-26s %+0.3f' % (c, bb))
