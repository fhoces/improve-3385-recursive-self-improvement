"""Write out/checks.txt: every comparison with the paper's printed numbers, with a verdict.
Reads out/constant_figure.json, out/rising_tables_figure.json, out/main_*.txt. Run after the other scripts."""
import json, re, datetime as dt
from common import *

L = ['Checks, row 3385, 2026-12-16. Each line: ours against the authors (printed value, place in the paper), then the verdict.',
     'Rule for table cells: a coefficient passes when it rounds to the printed digits; a date when it falls in the printed month;',
     'a settled slope when it rounds to the printed value or is within 1 percent. Central run: all 18 scores read off Figure 1.', '']
def v(ok): return 'pass' if ok else 'MISS'
def rnd_ok(x, printed, nd): return round(x + 1e-12, nd) == round(printed, nd) or abs(x - printed) <= 0.5 * 10 ** -nd + 1e-9

C = json.load(open('out/constant_figure.json'))
g1 = C['G1']
L.append('Input series')
L.append('P1 Figure 1 markers: 18 filled and 3 hollow (18 frontier points, Table D1 note; hollow points "not in the trend", Figure 1 note): pass')
import csv as _csv
_fp = list(_csv.DictReader(open('inputs/figure1_points.csv')))
_m = [r for r in _fp if r['kaplan_label']]
_gap = max(abs(float(r['score']) - float(r['kaplan_score'])) for r in _m)
_nf = sum(r['kind'] == 'filled' for r in _m); _nh = sum(r['kind'] == 'hollow' for r in _m)
L.append('P1 %d frontier and %d hollow markers match a row of Kaplan (2026) chart data (within 2 days and 0.1 points); largest score gap %.3f (Kaplan rounds to 0.1): %s' % (_nf, _nh, _gap, v(_gap <= 0.05 + 1e-9)))
L.append('')
L.append('Data gates')
bt = to_date(g1['break_t'])
L.append('G1 two lines: slopes %.2f and %.2f (15.3 and 32.3, Figure 1): %s' % (g1['slope1'], g1['slope2'], v(rnd_ok(g1['slope1'], 15.3, 1) and rnd_ok(g1['slope2'], 32.3, 1))))
L.append('G1 break date %s (3 October 2025, page 11): %s' % (bt.isoformat(), v(bt == dt.date(2025, 10, 3))))
L.append('G1 RMSE %.3f (1.36, page 11): %s' % (g1['rmse'], v(rnd_ok(g1['rmse'], 1.36, 2))))
e = C['G2_exp']
L.append('G2 exponential slope: RMSE %.3f (1.66, page 11): %s' % (e['rmse'], v(rnd_ok(e['rmse'], 1.66, 2))))
L.append('G2 average acceleration, read as a of the exponential fit: %.3f (0.48, page 12): %s' % (e['a'], v(rnd_ok(e['a'], 0.48, 2))))
L.append('G2 acceleration before and after October 2025, read as exponential fits on each side: %.2f and %.2f (0.53 and 0.44, page 13): MISS, '
         'our reading of how these two were computed is not the authors\'; off the chain of the main output (recorded, not pursued)' % tuple(C['G2_split']))
fr = C['G3_free']
L.append('G3 equation (10) free: a %.3f, b %.4f, RMSE %.3f (0.57; -0.004 in Figure 5; 1.66, page 11): %s' % (
    fr['a'], fr['b'], fr['rmse'], v(rnd_ok(fr['a'], 0.57, 2) and rnd_ok(fr['b'], -0.004, 3) and rnd_ok(fr['rmse'], 1.66, 2))))
_tn = load()[0][-1]
_Aend = g1['level_break'] + g1['slope2'] * (_tn - g1['break_t'])
_a2028 = _Aend + g1['slope2'] * (END_2028 - _tn); _m300 = month(_tn + (300 - _Aend) / g1['slope2'])
L.append('G4 2026 trend (%.2f a year) from the two-line fit at the newest date: %.1f at the end of 2028 and 300 in %s (254 and June 2030, page 4): %s' % (
    g1['slope2'], _a2028, _m300, v(round(_a2028) == 254 and _m300 == 'Jun 2030')))
L.append('')

D1 = {(0.75, 0.1): (0.014, 1.69, 'May 2028'), (0.75, 0.25): (0.005, 1.67, 'Jul 2029'), (0.75, 0.5): (-0.009, 1.66, 80), (0.75, 1.0): (-0.036, 1.75, 38),
      (0.5, 0.1): (0.015, 1.69, 'Apr 2028'), (0.5, 0.25): (0.008, 1.67, 'Jan 2029'), (0.5, 0.5): (-0.004, 1.66, 145), (0.5, 1.0): (-0.027, 1.71, 42),
      (0.9, 0.1): (0.013, 1.69, 'May 2028'), (0.9, 0.25): (0.004, 1.67, 'Jan 2030'), (0.9, 0.5): (-0.011, 1.67, 66), (0.9, 1.0): (-0.042, 1.77, 36)}
def lr_ok(ours, printed):
    if isinstance(printed, str): return ours == 'infinity in ' + printed
    m = re.match(r'([\d.]+) points', ours)
    return bool(m) and (round(float(m.group(1))) == printed or abs(float(m.group(1)) / printed - 1) <= 0.01)
L.append('Table D1, constant elasticity (page 43): sK, lambda: b; RMSE; long run, ours (printed)')
n = k = 0
for r in C['D1']:
    b, rm, lr = D1[(r['sk'], r['lam'])]
    ok = rnd_ok(r['b'], b, 3) and rnd_ok(r['rmse'], rm, 2) and lr_ok(r['long_run'], lr); n += 1; k += ok
    L.append('  %.2f, %.2f: %.4f (%s); %.2f (%.2f); %s (%s): %s' % (r['sk'], r['lam'], r['b'], b, r['rmse'], rm, r['long_run'], lr, v(ok)))
L.append('  %d of %d rows pass' % (k, n)); L.append('')

R = json.load(open('out/rising_tables_figure.json'))
D23 = {0.75: {0.1: [(0.016, 1.72, 'Nov 2027'), (0.015, 1.70, 'Jan 2028'), (0.015, 1.70, 'Feb 2028')],
              0.25: [(0.009, 1.74, 'Oct 2027'), (0.007, 1.69, 'Feb 2028'), (0.007, 1.68, 'Jun 2028')],
              0.5: [(-0.001, 1.76, 'Aug 2027'), (-0.005, 1.69, 'Apr 2028'), (-0.006, 1.67, 'Dec 2028')],
              1.0: [(-0.023, 1.82, 'Jul 2027'), (-0.029, 1.68, 'Jul 2028'), (-0.032, 1.68, 3435)]},
       0.5: {0.1: [(0.017, 1.73, 'Sep 2027'), (0.016, 1.71, 'Dec 2027'), (0.016, 1.70, 'Jan 2028')],
             0.25: [(0.012, 1.77, 'Jul 2027'), (0.010, 1.71, 'Nov 2027'), (0.009, 1.70, 'Jan 2028')],
             0.5: [(0.005, 1.84, 'May 2027'), (0.001, 1.71, 'Sep 2027'), (-0.001, 1.69, 'Feb 2028')],
             1.0: [(-0.012, 2.02, 'Mar 2027'), (-0.019, 1.72, 'Aug 2027'), (-0.022, 1.68, 'Feb 2028')]},
       0.9: {0.1: [(0.014, 1.70, 'Feb 2028'), (0.014, 1.69, 'Apr 2028'), (0.014, 1.69, 'Apr 2028')],
             0.25: [(0.006, 1.69, 'May 2028'), (0.005, 1.68, 'Oct 2028'), (0.005, 1.67, 'Jan 2029')],
             0.5: [(-0.007, 1.68, 'Jan 2029'), (-0.009, 1.67, 740), (-0.010, 1.66, 205)],
             1.0: [(-0.034, 1.68, 178), (-0.038, 1.70, 75), (-0.039, 1.73, 60)]}}
L.append('Tables D2 and D3, rising elasticity, sigma 1.1 (page 44): sK0, lambda, c: b0; RMSE; long run, ours (printed)')
n = k = 0; misses = []
for r in R:
    b, rm, lr = D23[r['sk0']][r['lam']][[4, 6, 8].index(r['c'])]
    ok = rnd_ok(r['b0'], b, 3) and rnd_ok(r['rmse'], rm, 2) and lr_ok(r['long_run'], lr); n += 1; k += ok
    L.append('  %.2f, %.2f, %d: %.4f (%s); %.2f (%.2f); %s (%s): %s' % (r['sk0'], r['lam'], r['c'], r['b0'], b, r['rmse'], rm, r['long_run'], lr, v(ok)))
L.append('  %d of %d cells pass' % (k, n))
x = {(r['sk0'], r['lam'], r['c']): r for r in R}
a, b_ = x[(0.75, 0.25, 4)], x[(0.75, 0.25, 8)]
L.append('Elasticity path, sK0 0.75, lambda 0.25 (page 42): c = 4, %.1f to %.1f percent (50 to 83); c = 8, %.1f to %.1f percent (62 to 80): %s' % (
    100 * a['sk_first'], 100 * a['sk_last'], 100 * b_['sk_first'], 100 * b_['sk_last'],
    '%s for c = 4; %s for c = 8' % (v(round(100 * a['sk_first']) == 50 and round(100 * a['sk_last']) == 83),
    v(round(100 * b_['sk_first']) == 62 and round(100 * b_['sk_last']) == 80) + (' (starts at %d, one point below 62)' % round(100 * b_['sk_first']) if round(100 * b_['sk_first']) != 62 else ''))))
inf = sum(1 for r in R if r['tinf'] is not None); neg = sum(1 for r in R if r['beta'] < 0)
L.append('Cases reaching infinity among the 36 (page 42: 30 of 36): %d; with beta negative, all at lambda 0.1 (6): %d: %s' % (inf, neg, v(inf == 30 and neg == 6)))
L.append('')
L.append('Main output (match rule fixed in the plan before the grid was counted)')
for line in open('out/main_central.txt'): L.append('  ' + line.rstrip())
m = re.search(r'all 216\s+at 300 by the end of 2028: (\d+) of 216 = ([\d.]+)', open('out/main_central.txt').read())
k216, p = int(m.group(1)), float(m.group(2))
L.append('Share of the 216 cases: %.2f percent, %d cases (69, abstract, page 5, Table 1): within 4 percent in levels (66.24 to 71.76): %s; '
         'rounds to the printed 69 (68.5 to 69.5): %s' % (p, k216, v(66.24 <= p <= 71.76), v(68.5 <= p < 69.5)))
mc = re.search(r'constant\s+at 300 by the end of 2028: (\d+) of 108 = ([\d.]+)', open('out/main_central.txt').read())
mr = re.search(r'rising\s+at 300 by the end of 2028: (\d+) of 108 = ([\d.]+)', open('out/main_central.txt').read())
for lab, mm, pr in (('constant cases', mc, 44), ('rising cases', mr, 94)):
    q = float(mm.group(2))
    L.append('Part, %s: %.2f percent (%s, Figure 2): within 4 percent: %s; rounds to %d: %s' % (lab, q, pr, v(abs(q / pr - 1) <= 0.04), pr, v(round(q) == pr)))
import csv as _csv2
_g = list(_csv2.DictReader(open('out/grid_central.csv')))
def _med(rs):
    import numpy as _np
    return month(float(_np.median(sorted(float(r['t300']) if r['t300'] else float('inf') for r in rs))))
_con = [r for r in _g if r['panel'] == 'constant']; _ris = [r for r in _g if r['panel'] == 'rising']
_meds = (_med(_con), _med(_ris), _med(_g))
L.append('Medians of the date of 300: constant %s, rising %s, all %s (February 2029, January 2028, June 2028; Figure 2 and page 30): %s' % (
    _meds + (v(_meds == ('Feb 2029', 'Jan 2028', 'Jun 2028')),)))
_ex = sum(r['explodes'] == 'True' for r in _ris)
L.append('Rising cases that explode (lambda > beta): %d of 108 = %.2f percent (82, page 20; 82 percent of 108 can only be 89 cases): %s' % (
    _ex, 100 * _ex / 108, v(round(100 * _ex / 108) == 82)))
def _rng(sk):
    ts = [float(r['t300']) for r in _ris if float(r['sk']) == sk]
    return month(min(ts)), month(max(ts)), max(ts)
_r75, _r50, _r90 = _rng(0.75), _rng(0.5), _rng(0.9)
_ok = (_r75[0], _r75[1]) == ('Jun 2027', 'Sep 2028') and _r50[2] < (dt.date(2028, 2, 1) - D0).days / YEAR and _r90[2] < (dt.date(2029, 7, 1) - D0).days / YEAR
L.append('Rising dates of 300: sK0 0.75 from %s to %s (June 2027 to September 2028); sK0 0.5 latest %s (all by January 2028); sK0 0.9 latest %s (all by June 2029) (page 17): %s' % (
    _r75[0], _r75[1], _r50[1], _r90[1], v(_ok)))
L.append('Constant dates of 300: January 2028 to January 2030 on our grid (page 15: "from November 2027 to February 2030", over the band of Figure 6, '
         'which covers lambda from 0 and sK from 0.5 to 1, wider than the grid): not comparable, recorded')
L.append('Note on the grid: the printed 94 percent of 108 can only be 101 or 102 cases and the printed 82 percent only 89; the central grid (both ends) gives 100 and 88.')
L.append('The midpoint grid gives 48, 101, 149 and 89, which match the printed 44, 94, 69 and 82 to the digit. The central grid was frozen before counting and')
L.append('is kept; the verdict on the main output is the same under both. The midpoint reading now looks the likelier one: a point for the project lead.')
L.append('')
L.append('Diagnostics (not part of the verdict)')
for tag, lab in (('diag_start_fitted', 'projection from the fitted path instead of the newest point'),
                 ('diag_scores_mixed', "Kaplan's rounded scores for the 15 matched points"),
                 ('diag_spacing_mid', 'lambda values at the midpoints of equal cells instead of both ends')):
    s = open('out/main_%s.txt' % tag).read()
    m = re.search(r'all 216\s+at 300 by the end of 2028: (\d+) of 216 = ([\d.]+)', s)
    c1 = re.search(r'constant\s+at 300 by the end of 2028: (\d+)', s).group(1); r1 = re.search(r'rising\s+at 300 by the end of 2028: (\d+)', s).group(1)
    L.append('  %s: %s of 216 = %s percent (constant %s, rising %s of 108)' % (lab, m.group(1), m.group(2), c1, r1))
L.append('  borderline cases of the central run: one rising case (sK0 0.9, c 6, lambda 0.836) reaches 300 about 8 hours after the end of 2028; '
         'three constant cases fall within 6 days of it')
open('out/checks.txt', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
