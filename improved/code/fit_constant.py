"""Data gates G1 to G4 and the constant-elasticity fits (paper, Section 3; Table D1).
Closed form of equation (10), d ln D/dt = a + b D with D = dAECI/dt, from a reference date t0:
  AECI(t) = A0 - (1/b) ln(1 - (b D0 / a)(exp(a s) - 1)),  s = t - t0   (b -> 0: A0 + (D0/a)(exp(a s) - 1)).
Run: python3 code/fit_constant.py [--scores figure|mixed]"""
import sys, json
import numpy as np
from scipy.optimize import least_squares
from common import *

T0 = T_SK0   # reference date for the parameters (any date gives the same fit)

def rise(s, a, b, D0):
    """AECI(t) - A0, stable as b -> 0 and a -> 0."""
    e = np.expm1(a * s) / a if abs(a) > 1e-12 else s
    x = -b * D0 * e
    with np.errstate(invalid='ignore', divide='ignore'):
        f = np.where(np.abs(x) < 1e-12, 1.0, np.log1p(x) / np.where(x == 0, 1, x))
    return D0 * e * f, x

def fit(t, y, a=None, b=None):
    """Least squares on levels. a, b fixed if given, else free. A0 is solved exactly at each step."""
    s = t - T0
    def unpack(p):
        i = 0; lnD = p[i]; i += 1
        aa = a if a is not None else p[i]; i += a is None
        bb = b if b is not None else p[i]
        return aa, bb, np.exp(lnD)
    def res(p):
        aa, bb, D = unpack(p)
        r, x = rise(s, aa, bb, D)
        if np.any(x <= -1) or not np.all(np.isfinite(r)): return np.full(len(t), 1e3)
        A0 = np.mean(y - r)
        return A0 + r - y
    best = None
    for lnD in np.log([10, 20, 30, 50]):
        for a0 in ([0.1, 0.5, 1.0, 2.0] if a is None else [None]):
            for b0 in ([-0.03, -0.005, 0.0, 0.005, 0.015] if b is None else [None]):
                p0 = [lnD] + ([a0] if a is None else []) + ([b0] if b is None else [])
                try:
                    r = least_squares(res, p0, xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=20000)
                except Exception:
                    continue
                if best is None or r.cost < best.cost: best = r
    aa, bb, D = unpack(best.x)
    rr, _ = rise(s, aa, bb, D)
    A0 = float(np.mean(y - rr))
    return dict(a=float(aa), b=float(bb), D0=float(D), A0=A0, rmse=rmse(A0 + rr - y))

def slope_at(f, t):
    s = t - T0
    a, b, D0 = f['a'], f['b'], f['D0']
    return D0 * np.exp(a * s) / (1 - (b * D0 / a) * np.expm1(a * s))

def level_at(f, t):
    r, _ = rise(np.array([t - T0]), f['a'], f['b'], f['D0'])
    return f['A0'] + float(r[0])

def t_infinity(a, b, D, t_from):
    """Date the AECI reaches infinity from slope D at t_from (b > 0), else None."""
    if b <= 0: return None
    return t_from + np.log1p(a / (b * D)) / a

def t_reach(a, b, D, A, t_from, target=TARGET):
    """Date the AECI reaches target from level A and slope D at t_from."""
    gap = target - A
    if gap <= 0: return t_from
    q = gap if abs(b * gap) < 1e-12 else -np.expm1(-b * gap) / b
    return t_from + np.log1p(a * q / D) / a

def long_run(f, t_from):
    if f['b'] > 0: return 'infinity in ' + month(t_infinity(f['a'], f['b'], slope_at(f, t_from), t_from))
    return '%.0f points a year' % (-f['a'] / f['b'])

def hinge(t, y):
    """Two straight lines joined at a break date, the break chosen on a daily grid."""
    best = None
    for k in np.arange(t[2], t[-3], 1 / YEAR):
        X = np.column_stack([np.ones_like(t), t - k, np.maximum(t - k, 0)])
        c, *_ = np.linalg.lstsq(X, y, rcond=None)
        r = rmse(X @ c - y)
        if best is None or r < best[0]: best = (r, k, c)
    r, k, c = best
    return dict(rmse=r, break_t=k, slope1=c[1], slope2=c[1] + c[2], level_break=c[0])

if __name__ == '__main__':
    scores = sys.argv[sys.argv.index('--scores') + 1] if '--scores' in sys.argv else 'figure'
    t, y = load(scores=scores)
    out = {}
    h = hinge(t, y); out['G1'] = h
    print('G1 two lines: slopes %.2f and %.2f a year, break %s, RMSE %.3f' % (h['slope1'], h['slope2'], to_date(h['break_t']), h['rmse']))
    e = fit(t, y, b=0.0); out['G2_exp'] = e
    print('G2 exponential: a %.3f, RMSE %.3f' % (e['a'], e['rmse']))
    pre, post = t < h['break_t'], t >= h['break_t']
    e1, e2 = fit(t[pre], y[pre], b=0.0), fit(t[post], y[post], b=0.0)
    out['G2_split'] = [e1['a'], e2['a']]
    print('G2 exponential before and after the break: a %.3f (%d points) and %.3f (%d points)' % (e1['a'], pre.sum(), e2['a'], post.sum()))
    fr = fit(t, y); out['G3_free'] = fr
    print('G3 equation (10) free: a %.3f, b %.4f, RMSE %.3f' % (fr['a'], fr['b'], fr['rmse']))
    tn, yn = t[-1], y[-1]
    for lab, A_end in [('newest point', yn), ('two-line fit at the newest date', h['level_break'] + h['slope2'] * (tn - h['break_t']))]:
        print('G4 2026 trend (%.1f a year) from the %s: %.1f at the end of 2028, 300 in %s' % (h['slope2'], lab,
              A_end + h['slope2'] * (END_2028 - tn), month(tn + (300 - A_end) / h['slope2'])))
    rows = []
    print('Table D1: sK, lambda, a, b, RMSE, long run (from the newest point)')
    for sk in (0.75, 0.5, 0.9):
        for lam in (0.1, 0.25, 0.5, 1.0):
            a = lam * g_kappa(sk)
            f = fit(t, y, a=a)
            lr = long_run(f, tn)
            rows.append(dict(sk=sk, lam=lam, a=a, b=f['b'], rmse=f['rmse'], long_run=lr))
            print('  %.2f %.2f  a %.2f  b %.4f  RMSE %.2f  %s' % (sk, lam, a, f['b'], f['rmse'], lr))
    out['D1'] = rows
    json.dump(out, open('out/constant_%s.json' % scores, 'w'), indent=1, default=float)
