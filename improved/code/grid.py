"""The 216 cases of panels 1 and 2 of Figure 2 and the main output: the share whose AECI reaches 300 by the end of 2028.
Constant cases: 36 values of lambda x sK 0.5, 0.75, 0.9 (closed form). Rising cases: 12 values x sK0 0.5, 0.75, 0.9
x c 4, 6, 8 (system (25)). Lambda values evenly spaced on [0.1, 1] with both ends (central; the paper prints only
"uniform on [0.1, 1]").
Run: python3 code/grid.py [--scores figure|mixed] [--start newest|fitted] [--spacing ends|mid] [--tag name]"""
import sys, csv, json
import numpy as np
from common import *
import fit_constant as fc
import fit_rising as fr

def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default

def lambdas(n, spacing):
    if spacing == 'ends': return np.linspace(0.1, 1.0, n)
    return 0.1 + (np.arange(n) + 0.5) * 0.9 / n        # midpoints of n equal cells

if __name__ == '__main__':
    scores, start, spacing = arg('--scores', 'figure'), arg('--start', 'newest'), arg('--spacing', 'ends')
    tag = arg('--tag', 'central')
    t, y = load(scores=scores)
    tn, yn = t[-1], y[-1]
    rows = []
    for sk in (0.5, 0.75, 0.9):
        for lam in lambdas(36, spacing):
            a = lam * g_kappa(sk)
            f = fc.fit(t, y, a=a)
            D = fc.slope_at(f, tn)
            A = yn if start == 'newest' else fc.level_at(f, tn)
            t300 = fc.t_reach(a, f['b'], D, A, tn)
            tinf = fc.t_infinity(a, f['b'], D, tn)
            rows.append(dict(panel='constant', sk=sk, lam=lam, c='', b=f['b'], beta='', rmse=f['rmse'],
                             t300=t300, date300=to_date(t300), explodes=f['b'] > 0, date_inf=to_date(tinf)))
    for sk0 in (0.5, 0.75, 0.9):
        for c in (4, 6, 8):
            for lam in lambdas(12, spacing):
                f = fr.fit_case(t, y, lam, sk0, c)
                t300, tinf = fr.project(f, yn, start=start)
                rows.append(dict(panel='rising', sk=sk0, lam=lam, c=c, b=f['b0'], beta=f['beta'], rmse=f['rmse'],
                                 t300=t300, date300=to_date(t300), explodes=lam > f['beta'], date_inf=to_date(tinf)))
    with open('out/grid_%s.csv' % tag, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader()
        for r in rows: w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
    def share(rs):
        k = sum(1 for r in rs if r['t300'] is not None and r['t300'] < END_2028)
        return k, len(rs), 100 * k / len(rs)
    def median_date(rs):
        ts = sorted(r['t300'] if r['t300'] is not None else np.inf for r in rs)
        return month(float(np.median(ts)))
    con = [r for r in rows if r['panel'] == 'constant']; ris = [r for r in rows if r['panel'] == 'rising']
    lines = ['Run: scores %s, start %s, lambda spacing %s' % (scores, start, spacing)]
    for lab, rs in (('constant', con), ('rising', ris), ('all 216', rows)):
        k, n, p = share(rs)
        lines.append('%-9s at 300 by the end of 2028: %d of %d = %.2f percent; median date of 300: %s' % (lab, k, n, p, median_date(rs)))
    lines.append('rising cases that explode (lambda > beta): %d of 108 = %.1f percent' % (sum(r['explodes'] for r in ris), 100 * sum(r['explodes'] for r in ris) / 108))
    ts = [r['t300'] for r in con if r['t300'] is not None]
    lines.append('constant cases, dates of 300 from %s to %s' % (month(min(ts)), month(max(ts))))
    for sk0 in (0.5, 0.75, 0.9):
        ts = [r['t300'] for r in ris if r['sk'] == sk0]
        lines.append('rising cases, sK0 %.2f, dates of 300 from %s to %s' % (sk0, month(min(ts)), month(max(ts))))
    open('out/main_%s.txt' % tag, 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
