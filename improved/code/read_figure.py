"""Read the model markers of Figure 1 (PDF page 2) of the paper from its vector drawings and match them to the
chart data embedded in Kaplan (2026). Writes inputs/figure1_points.csv and inputs/aeci_points.csv (the series used
by the fits). Run from the working folder: python3 code/read_figure.py"""
import csv, datetime as dt, json, re, html
import fitz

PDF = 'inputs/paper.pdf'
D0 = dt.date(2024, 1, 1)

def kaplan_rows(path='inputs/kaplan-page.html'):
    """Chart data of Kaplan's Figure 2 (AECI), from the Next.js data block of the page source."""
    raw = open(path, encoding='utf-8').read()
    blocks = re.findall(r'self\.__next_f\.push\(\[1,"(series,x,y,label.*?)"\]\)', raw, re.S)
    assert len(blocks) == 1, len(blocks)
    text = blocks[0].replace('\\n', '\n')
    rows = list(csv.DictReader(text.splitlines()))
    for r in rows:
        x = float(r['x']); y = int(x); n = (dt.date(y + 1, 1, 1) - dt.date(y, 1, 1)).days
        r['day'] = (dt.date(y, 1, 1) - D0).days + (x - y) * n     # days since 1 Jan 2024
    return rows

def figure_points():
    p = fitz.open(PDF)[1]
    dr = p.get_drawings()
    xt, yt, marks = [], [], []
    for g in dr:
        r = g['rect']
        if 4.6 < r.width < 5.3 and 4.6 < r.height < 5.3 and g.get('fill') is not None:
            kind = 'hollow' if min(g['fill']) > 0.99 else 'filled'   # hollow markers: white fill, grey stroke
            marks.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, kind))
        elif r.width < 0.01 and 1 < r.height < 3 and r.y0 > 420:
            xt.append(r.x0)
        elif r.height < 0.01 and 1 < r.width < 3:
            yt.append(r.y0)
    xt, yt = sorted(xt), sorted(yt)
    # x ticks: 1 Jan 2024, 1 Jul 2024, ..., 1 Jan 2027 (7 ticks); y ticks 200 (top) to 110 (bottom), every 10
    assert len(xt) == 7 and len(yt) == 10, (len(xt), len(yt))
    days_per_pt = (dt.date(2027, 1, 1) - D0).days / (xt[-1] - xt[0])
    pts_per_y = 90 / (yt[-1] - yt[0])
    out = []
    for x, y, kind in sorted(marks):
        day = (x - xt[0]) * days_per_pt
        out.append(dict(date=(D0 + dt.timedelta(days=round(day))).isoformat(), day=round(day, 2),
                        score=round(110 + (yt[-1] - y) * pts_per_y, 2), kind=kind))
    return out

def match(pts, kap):
    """Match each figure marker to a Kaplan row of an Anthropic series (ant, oth, int): within 2 days and 0.1 points."""
    an = [r for r in kap if r['series'] in ('ant', 'oth', 'int')]
    for p in pts:
        hits = [r for r in an if abs(r['day'] - p['day']) <= 2 and abs(float(r['y']) - p['score']) <= 0.1]
        assert len(hits) <= 1
        p['kaplan_label'] = hits[0]['label'] if hits else ''
        p['kaplan_score'] = hits[0]['y'] if hits else ''
        p['kaplan_day'] = round(hits[0]['day'], 2) if hits else ''
    return pts

if __name__ == '__main__':
    kap = kaplan_rows()
    with open('inputs/kaplan_aeci_chart_data.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(kap[0].keys())); w.writeheader(); w.writerows(kap)
    pts = match(figure_points(), kap)
    with open('inputs/figure1_points.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(pts[0].keys())); w.writeheader(); w.writerows(pts)
    # The series used by the fits: the 18 filled (frontier) markers; date from the figure (whole days);
    # score from Kaplan's chart data where a row matches, otherwise read off the figure (choices.tsv).
    with open('inputs/aeci_points.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['date', 'day', 'score', 'score_source', 'name_on_kaplan'])
        for p in pts:
            if p['kind'] != 'filled': continue
            src = 'kaplan' if p['kaplan_label'] else 'figure'
            w.writerow([p['date'], round(p['day']), p['kaplan_score'] or p['score'], src, p['kaplan_label']])
    unmatched = [r['label'] for r in kap if r['series'] in ('ant','oth','int') and
                 not any(p['kaplan_label'] == r['label'] for p in pts)]
    print('figure markers', len(pts), 'filled', sum(p['kind']=='filled' for p in pts),
          'matched to Kaplan', sum(bool(p['kaplan_label']) for p in pts))
    print('Kaplan Anthropic rows not in the figure:', unmatched)
    for p in pts: print(p)
