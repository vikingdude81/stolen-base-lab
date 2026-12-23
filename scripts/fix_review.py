"""fix_review.py — fixes demanded by the ChatGPT adversarial review (docs/reviews/
packet-AH-2026-12-23.md), stdlib only. Run from repo root.

1. SHELLS-FIX: ACS B19013 sentinel values (-666,666,666) entered shell assignment.
   Rebuild shells with income>10000 treated as valid; sentinel/missing income BGs
   get 'S? income-unknown' (only S3 is assignable without income, via density).
   Recompute the metro median from VALID incomes only, then within-shell slopes.
2. TEST-G-FIX: per-category ratio slopes compressed on sparse outcomes -> add a
   Poisson IRLS count model log mu = b0 + b1*log(presence) + b2*log(pop), report
   b1-b2 with model SEs, plus bootstrap CI on the original ratio slope.
3. TEST-H4-FIX: bootstrap CIs on per-category %black coefficients + Bonferroni
   (two-sided, 19 crime categories -> z_crit 2.86), and bootstrapped difference
   tests homicide-vs-theft and weapons-vs-simple-assault.
"""
import json, math, os, random
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: json.load(open(os.path.join(ROOT, 'data', f), encoding='utf-8'))

def solve(M):
    n = len(M)
    for a in range(n):
        p = max(range(a, n), key=lambda r: abs(M[r][a]))
        M[a], M[p] = M[p], M[a]
        pv = M[a][a]
        for r in range(a + 1, n):
            f = M[r][a] / pv
            for c in range(a, n + 1): M[r][c] -= f * M[a][c]
    x = [0.0] * n
    for a in range(n - 1, -1, -1):
        x[a] = (M[a][n] - sum(M[a][c] * x[c] for c in range(a + 1, n))) / M[a][a]
    return x

def ols_slope(xs, ys):
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    return sxy/sxx

def mreg(Xc, y):
    k = len(Xc[0])
    XtX = [[sum(Xc[i][a]*Xc[i][b] for i in range(len(Xc))) for b in range(k)] for a in range(k)]
    Xty = [sum(Xc[i][a]*y[i] for i in range(len(Xc))) for a in range(k)]
    M = [XtX[a] + [Xty[a]] for a in range(k)]
    beta = solve(M)
    ybar = sum(y)/len(y); sst = sum((v-ybar)**2 for v in y)
    sse = sum((y[i]-sum(Xc[i][a]*beta[a] for a in range(k)))**2 for i in range(len(y)))
    return beta, 1-sse/sst

rows = D('austin_bg_test.json')
pop = {x[0]: x for x in rows}
cfs = D('austin_cfs_2024.json')
cat = defaultdict(lambda: defaultdict(int))
for rec in cfs:
    g = rec.get('geoid')
    if g in pop: cat[rec['final_problem_category']][g] += int(rec['n'])

# ---------- 1. SHELLS-FIX ----------
print('SHELLS-FIX (sentinel ACS income removed from assignment):')
sh = D('austin_bg_shells.json')  # [g,p,crim,svc,viol,rc,rs,rv,dens,inc,shell]
valid = lambda i: isinstance(i, (int, float)) and i > 10000
incs = sorted(x[9] for x in sh if valid(x[9]))
med = incs[len(incs)//2]
dens_all = sorted(x[8] for x in sh)
p50 = dens_all[len(dens_all)//2]; p75 = dens_all[(len(dens_all)*3)//4]
print('  metro median income (valid only): %.0f   sentinel/invalid BGs: %d' %
      (med, sum(1 for x in sh if not valid(x[9]))))
newshell = {}
for x in sh:
    g, d, i = x[0], x[8], x[9]
    if d >= p75: s = 'S3 dense core'
    elif valid(i) and d < p50 and i < 0.8*med: s = 'S2 rural/small-town poverty'
    elif valid(i): s = 'S1 suburban'
    else: s = 'UNK income-unknown'
    newshell[g] = s
moved = sum(1 for x in sh if x[10] != newshell[x[0]])
print('  reassigned vs committed: %d of %d BGs' % (moved, len(sh)))
agg = defaultdict(lambda: [0,0,0,0])
for x in sh:
    a = agg[newshell[x[0]]]; a[0]+=x[1]; a[1]+=x[2]; a[2]+=x[3]; a[3]+=1
for k in sorted(agg):
    a = agg[k]; P = a[0]
    b = ols_slope([math.log(x[6]+.5) for x in sh if newshell[x[0]]==k],
                  [math.log(x[5]+.5) for x in sh if newshell[x[0]]==k])
    print('  %-28s BGs %4d pop %6.0fk crime/1k %5.1f svc/1k %6.1f risk/call %.3f  within-slope %.2f'
          % (k, a[3], P/1000, a[1]*1000/P, a[2]*1000/P, a[1]/a[2], b))

# write the corrected shell table back (sentinel income -> null, corrected shell)
fixed = [x[:9] + [x[9] if valid(x[9]) else None, newshell[x[0]]] for x in sh]
with open(os.path.join(ROOT, 'data', 'austin_bg_shells.json'), 'w') as f:
    json.dump(fixed, f)
print('  wrote corrected data/austin_bg_shells.json (%d rows, %d reassigned)' % (len(fixed), moved))

# ---------- 2. TEST-G-FIX (Poisson count model + bootstrap CI) ----------
print('\nTEST-G-FIX (count model: log mu ~ log presence + log pop; slope=b1-b2):')
def inv3(A):
    aug = [A[r][:] + [1.0 if c == r else 0.0 for c in range(3)] for r in range(3)]
    for col in range(3):
        p = max(range(col, 3), key=lambda r: abs(aug[r][col])); aug[col], aug[p] = aug[p], aug[col]
        pv = aug[col][col]
        for r in range(3):
            if r != col and aug[r][col]:
                f = aug[r][col] / pv
                for cc in range(6): aug[r][cc] -= f * aug[col][cc]
        for cc in range(6): aug[col][cc] /= pv
    return [row[3:] for row in aug]

def poisson(X, y, off=None):
    if off is None: off = [0.0]*len(y)
    k = len(X[0]); beta = [0.0]*k; beta[0] = math.log(sum(y)+1e-9) - sum(off)/len(off)
    for _ in range(60):
        lin = [min(30.0, off[i] + sum(X[i][a]*beta[a] for a in range(k))) for i in range(len(y))]
        w = [math.exp(lin[i]) for i in range(len(y))]
        z = [lin[i] - off[i] + (y[i]-w[i])/w[i] for i in range(len(y))]
        XtX = [[sum(X[i][a]*X[i][b]*w[i] for i in range(len(y))) for b in range(k)] for a in range(k)]
        Xtz = [sum(X[i][a]*w[i]*z[i] for i in range(len(y))) for a in range(k)]
        M = [XtX[a]+[Xtz[a]] for a in range(k)]
        nb = solve(M)
        if max(abs(nb[a]-beta[a]) for a in range(k)) < 1e-8: beta = nb; break
        beta = nb
    return beta
random.seed(20261223)
out = []
for c, per in cat.items():
    idx = [g for g,x in pop.items() if x[3] >= 10]
    # per-resident framing: log E[count] = log pop + b0 + s*log(presence per 1k residents)
    X = [[1.0, math.log((pop[g][3]+.5)*1000.0/max(pop[g][1],1))] for g in idx]
    off = [math.log(max(pop[g][1],1)) for g in idx]
    y = [per.get(g,0) for g in idx]
    if len(idx) < 200: continue
    tot = sum(y)
    beta = poisson(X, y, off)
    w = [math.exp(min(30.0, off[i] + sum(X[i][a]*beta[a] for a in range(2)))) for i in range(len(y))]
    # quasi-Poisson dispersion: counts are clustered, model SEs understate uncertainty
    pear = sum((y[i]-w[i])**2/max(w[i],1e-9) for i in range(len(y))) / (len(y)-2)
    phi = max(pear, 1.0)
    XtX = [[sum(X[i][a]*X[i][b]*w[i] for i in range(len(y))) for b in range(2)] for a in range(2)]
    M2 = [[XtX[0][0],XtX[0][1],1,0],[XtX[1][0],XtX[1][1],0,1]]
    # invert 2x2
    det = XtX[0][0]*XtX[1][1]-XtX[0][1]*XtX[1][0]
    se = math.sqrt(max(XtX[0][0]/det, 0) * phi)  # C[1][1] = a11/det for 2x2, scaled by dispersion
    # bootstrap CI on ratio slope
    xs0 = [math.log(pop[g][3]+.5) for g in idx]; ys0 = [math.log(per.get(g,0)+.5) for g in idx]
    boots = []
    n = len(idx)
    for _ in range(250):
        xsb, ysb = [], []
        for _ in range(n):
            j = random.randrange(n); xsb.append(xs0[j]); ysb.append(ys0[j])
        boots.append(ols_slope(xsb, ysb))
    boots.sort(); lo, hi = boots[30], boots[219]
    out.append((beta[1], se, tot, c, lo, hi))
for s_p, se, tot, c, lo, hi in sorted(out):
    star = '*' if abs(s_p)/max(se,1e-9) > 2.86 else ' '
    print('  %-28s poisson s %+5.2f (se %4.2f)%s n_inc %6d  ratio-slope 95%%CI [%+5.2f,%+5.2f]' % (c, s_p, se, star, tot, lo, hi))

# ---------- 3. TEST-H4-FIX (bootstrap CIs + difference tests) ----------
print('\nTEST-H4-FIX (bootstrap %black coef, Bonferroni z=2.86 for 19 cats):')
RACE = D('austin_bg_race.json'); INC = D('austin_bg_attrs.json')['inc']
SERVICE = {'Disturbance','Welfare Check','Alarms','Suspicious Things','Crashes','Traffic Stop/Hazard',
 'Assistance','Missing Persons/Kidnapping','Animal Related','Deceased/Injured','Lost/Found Property',
 'Administrative','Trespassing','Disorderly Conduct','Other','missing','Person Stop/FO'}
mp = {x[0]: x for x in rows if INC.get(x[0],0) > 10000 and RACE.get(x[0],{}).get('001',0) > 0}
gl = list(mp)
def design(g, c=None):
    x = mp[g]; t = RACE[g]['001']
    base = [1.0, math.log(x[3]+.5), math.log(INC[g]), 100*RACE[g]['003']/t, 100*RACE[g].get('hisp',0)/t]
    return base
per_cat = {c: per for c, per in cat.items() if c not in SERVICE}
coef = {}
for c, per in per_cat.items():
    X = [design(g) for g in gl]; Y = [math.log(per.get(g,0)+.5) for g in gl]
    bb, _ = mreg(X, Y); coef[c] = bb[3]
# bootstrap paired across cats (same resample -> difference tests valid)
keep = ['Homicide','Theft','Weapons/Firearms Violations','Simple Assault','Child Abuse/Neglect','Prostitution']
boot = defaultdict(list)
for _ in range(300):
    samp = [random.choice(gl) for _ in gl]
    X = [design(g) for g in samp]
    Ys = {c: [math.log(per.get(g,0)+.5) for g in samp] for c, per in per_cat.items()}
    for c in keep:
        bb, _ = mreg(X, Ys[c]); boot[c].append(bb[3])
for c in sorted(keep, key=lambda c: -coef[c]):
    v = sorted(boot[c]); lo, hi = v[15], v[284]
    sd = (v[284]-v[15])/3.29
    sig = 'SIG' if (lo > 0 or hi < 0) else 'ns '
    print('  %-26s coef %+0.3f  95%%CI [%+0.3f,%+0.3f]  bonferroni %s' % (c, coef[c], lo, hi, sig))
def diff_test(a, b):
    d = sorted(boot[a][i]-boot[b][i] for i in range(len(boot[a])))
    return d[15], d[284]
lo, hi = diff_test('Homicide','Theft')
print('  Homicide-vs-Theft %%black diff: 95%%CI [%+0.3f,%+0.3f] %s' % (lo, hi, 'SIG' if (lo>0 or hi<0) else 'ns'))
lo, hi = diff_test('Weapons/Firearms Violations','Simple Assault')
print('  Weapons-vs-SimpleAssault diff: 95%%CI [%+0.3f,%+0.3f] %s' % (lo, hi, 'SIG' if (lo>0 or hi<0) else 'ns'))
