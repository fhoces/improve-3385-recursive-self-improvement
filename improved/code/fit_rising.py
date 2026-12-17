"""Rising compute elasticity (paper, Section 4 and Appendix B; Tables D2 and D3).
System (25):  dA/dt = D,  d ln D/dt = lam g_kappa(sK) + (lam sK - beta) D / c,
              logit sK(t) = logit sK0 + rho ((A(t) - A*)/c + (gK - gL)(t - t*)),  rho = 1 - 1/sigma,
with t* = 21 April 2026, A* the model's AECI on that date, and beta = lam sK0 - c b0 fixed.
The dynamics depend on A only through A - A*, so A* is solved exactly; b0 and ln D(t*) by least squares.
Run: python3 code/fit_rising.py [--scores figure|mixed]   (prints the checks of Tables D2 and D3)"""
import sys, json, math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from common import *

SIGMA = 1.1
GK, GL = LN5, LN2
RTOL, ATOL = 1e-9, 1e-11
L_INF = 30.0          # ln of the slope taken as "infinity" (about 1e13 points a year)
T_MAX = 60.0          # years after 2024 to simulate at most

def logistic(z): return 1 / (1 + math.exp(-z))
def logit(p): return math.log(p / (1 - p))

def rhs_factory(lam, beta, c, z_ref, A_ref, t_ref):
    rho = 1 - 1 / SIGMA
    def rhs(t, v):
        A, L = v
        sk = logistic(z_ref + rho * ((A - A_ref) / c + (GK - GL) * (t - t_ref)))
        D = math.exp(min(L, 200))
        return [D, lam * (sk * GK + (1 - sk) * GL) + (lam * sk - beta) * D / c]
    return rhs

def path(b0, L_star, lam, sk0, c, t):
    """Model AECI minus A* at the data dates (A* = 0 here), and the slope and elasticity at the first and last dates."""
    beta = lam * sk0 - c * b0
    rhs = rhs_factory(lam, beta, c, logit(sk0), 0.0, T_SK0)
    out = np.empty(len(t)); D = {}
    back, fwd = t[t < T_SK0], t[t >= T_SK0]
    for ts in (back[::-1], fwd):
        if len(ts) == 0: continue
        r = solve_ivp(rhs, (T_SK0, ts[-1]), [0.0, L_star], t_eval=ts, rtol=RTOL, atol=ATOL, method='RK45')
        if not r.success or r.y.shape[1] != len(ts): return None, None
        for k, tt in enumerate(ts):
            out[np.where(t == tt)[0][0]] = r.y[0, k]; D[tt] = r.y[1, k]
    return out, D

def fit_case(t, y, lam, sk0, c, b_start=0.0):
    def res(p):
        m, _ = path(p[0], p[1], lam, sk0, c, t)
        if m is None or not np.all(np.isfinite(m)): return np.full(len(t), 1e3)
        return m + np.mean(y - m) - y
    best = None
    for b in (b_start, b_start - 0.01, b_start + 0.01):
        for L0 in (math.log(25), math.log(40)):
            r = least_squares(res, [b, L0], x_scale=[0.01, 0.5], xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=400)
            if best is None or r.cost < best.cost: best = r
    b0, L_star = best.x
    m, Ls = path(b0, L_star, lam, sk0, c, t)
    A_star = float(np.mean(y - m))
    rho = 1 - 1 / SIGMA
    sk_at = lambda i: logistic(logit(sk0) + rho * ((m[i]) / c + (GK - GL) * (t[i] - T_SK0)))
    return dict(lam=lam, sk0=sk0, c=c, b0=float(b0), beta=float(lam * sk0 - c * b0), L_star=float(L_star),
                A_star=A_star, rmse=rmse(m + A_star - y), sk_first=sk_at(0), sk_last=sk_at(len(t) - 1),
                A_fit_last=float(m[-1] + A_star), L_last=float(Ls[t[-1]]), t_last=float(t[-1]))

def project(f, y_last, start='newest', target=TARGET):
    """Date the AECI reaches target, and the date of infinity (None if none), from the newest date.
    start='newest': level restarted at the newest observed score; 'fitted': the fitted path continued."""
    lam, sk0, c, beta = f['lam'], f['sk0'], f['c'], f['beta']
    t0 = f['t_last']; A0 = y_last if start == 'newest' else f['A_fit_last']
    rho = 1 - 1 / SIGMA
    z_last = logit(f['sk_last'])
    rhs = rhs_factory(lam, beta, c, z_last, A0, t0)
    hit = lambda t, v: v[0] - target; hit.terminal = False; hit.direction = 1
    inf = lambda t, v: v[1] - L_INF; inf.terminal = True; inf.direction = 1
    r = solve_ivp(rhs, (t0, T_MAX), [A0, f['L_last']], events=[hit, inf], rtol=RTOL, atol=ATOL, method='RK45')
    t300 = float(r.t_events[0][0]) if len(r.t_events[0]) else None
    if A0 >= target: t300 = t0
    tinf = float(r.t_events[1][0]) if len(r.t_events[1]) else None
    return t300, tinf

def long_run_text(f, tinf):
    if tinf is not None: return 'infinity in ' + month(tinf)
    lam, beta, c = f['lam'], f['beta'], f['c']
    if lam < beta: return '%.0f points a year' % (c * lam * GK / (beta - lam))
    return 'no infinity before %d' % (2024 + T_MAX)

if __name__ == '__main__':
    scores = sys.argv[sys.argv.index('--scores') + 1] if '--scores' in sys.argv else 'figure'
    t, y = load(scores=scores)
    rows = []
    for sk0 in (0.75, 0.5, 0.9):
        for lam in (0.1, 0.25, 0.5, 1.0):
            for c in (4, 6, 8):
                f = fit_case(t, y, lam, sk0, c)
                t300, tinf = project(f, y[-1])
                f['long_run'] = long_run_text(f, tinf); f['t300'] = t300; f['tinf'] = tinf
                rows.append(f)
                print('sK0 %.2f lam %.2f c %d: b0 %.4f RMSE %.2f %s | sK %.0f%% to %.0f%% | beta %.3f | 300 in %s' % (
                    sk0, lam, c, f['b0'], f['rmse'], f['long_run'], 100 * f['sk_first'], 100 * f['sk_last'], f['beta'], month(t300)), flush=True)
    json.dump(rows, open('out/rising_tables_%s.json' % scores, 'w'), indent=1, default=float)
