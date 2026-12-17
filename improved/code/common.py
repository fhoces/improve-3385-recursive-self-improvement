"""Shared pieces: the AECI series, time in years, dates, constants printed in the paper."""
import csv, datetime as dt, math
import numpy as np

D0 = dt.date(2024, 1, 1)            # time origin; t is in years of 365.25 days since this date
YEAR = 365.25
LN5, LN2 = math.log(5), math.log(2)  # compute grows 5 times a year, researchers 2 times (paper, Section 3.2)
T_SK0 = (dt.date(2026, 4, 21) - D0).days / YEAR   # 21 April 2026, the date of sK0 (Appendix B)
END_2028 = (dt.date(2029, 1, 1) - D0).days / YEAR # "by the end of 2028": a date before 1 January 2029
TARGET = 300.0

def load(path='inputs/aeci_points.csv', scores='figure'):
    """The 18 frontier points: t (years since 1 Jan 2024) and score.
    scores='figure' (central): all 18 read off Figure 1; 'mixed': Kaplan's chart value where matched, else the figure."""
    t, y = [], []
    fig = {}
    if scores == 'figure':
        for r in csv.DictReader(open('inputs/figure1_points.csv')):
            if r['kind'] == 'filled': fig[r['date']] = float(r['score'])
    for r in csv.DictReader(open(path)):
        t.append(int(r['day']) / YEAR)
        y.append(fig[r['date']] if scores == 'figure' else float(r['score']))
    return np.array(t), np.array(y)

def g_kappa(sk):
    return sk * LN5 + (1 - sk) * LN2

def to_date(t):
    if t is None or not np.isfinite(t): return None
    return D0 + dt.timedelta(days=float(t) * YEAR)

def month(t):
    d = to_date(t)
    return d.strftime('%b %Y') if d else 'never'

def rmse(res):
    return float(np.sqrt(np.mean(np.square(res))))
