# Row 3385: re-running "Recursive Self-Improvement and the Pace of AI Progress"

Charles I. Jones, Johannes Hermle, Benjamin F. Jones, Anton Korinek, Christopher Tonetti and Peter McCrory (The Anthropic
Institute Working Paper 2026-04, 10 December 2026) fit a model of AI automating AI research to Anthropic's version of the
Epoch Capabilities Index (AECI) and simulate it over 216 combinations of parameter values. Their main result: in 69
percent of those cases the index, now near 186, passes 300 before 2029. They published no code and no data. This folder
holds code written from the paper, the list of public inputs it reads, and the comparison with the published values.

## Scripts (run from this folder; `sh run_all.sh` runs them all in about one minute)

- `code/read_figure.py`: reads the 21 model markers of the paper's Figure 1 from the PDF's vector drawings (calibrated on
  the axis tick strokes), matches them to the chart data embedded in Kaplan (2026), and writes `inputs/figure1_points.csv`
  (every marker), `inputs/kaplan_aeci_chart_data.csv` (Kaplan's rows) and `inputs/aeci_points.csv` (the 18 frontier points).
  The first and the last are kept in this repository: the first is our reading of the figure, with the matching row of
  Kaplan's chart data beside it; the last takes Kaplan's rounded value for the 15 points it shares (used only by the
  diagnostic run `--scores mixed`) and the figure's value for the other 3. Kaplan's rows are not kept, since they are an
  extract of a public page that the script writes again at each run.
- `code/common.py`: the series loader, time in years of 365.25 days from 1 January 2024, the printed constants.
- `code/fit_constant.py`: the data gates (two-line fit, exponential slope, equation (10) with a free) and the
  constant-elasticity fits with a = lambda g_kappa imposed (Table D1), from the closed form of equation (10).
- `code/fit_rising.py`: the rising-elasticity system of equation (25) (Appendix B), fitted by least squares around
  21 April 2026 and projected forward (Tables D2 and D3).
- `code/grid.py`: the 216 cases of the first two panels of Figure 2 and the share that reaches 300 by the end of 2028.
- `code/checks.py`: writes `out/checks.txt`, every comparison with a number the paper prints.

Python 3 with numpy, scipy and PyMuPDF (fitz).

## Inputs and how to get them

| File | What | Source |
|---|---|---|
| `inputs/paper.pdf` | the working paper; Figure 1 (page 2) carries the 21 markers as vector drawings | https://www.anthropic.com/research/working-papers/2026-04 (public; save the PDF linked there as `inputs/paper.pdf`) |
| `inputs/kaplan-page.html` | Kaplan (2026), "Measuring model capabilities for pacing the frontier"; the chart data of its Figure 2 sit in the page source | https://www.anthropic.com/research/measuring-capabilities-pacing-frontier (public; a plain script request answers, save the page source as `inputs/kaplan-page.html`) |
| printed constants | compute grows 5 times a year, researchers 2 times; sK 0.5, 0.75, 0.9; c 4, 6, 8; sigma 1.1 | the paper, pages 4, 13, 17 and 38 |

`inputs/SOURCES.txt` gives the address, date and sha256 of each file. Neither file is kept in this repository. Kaplan's
page is a live page and may change after 16 December 2026; check its sha256 before running.

The paper's AECI series is "the data behind Kaplan (2026)", but Kaplan's chart plots only part of it: 15 of the 18
frontier points and 2 of the 3 points below the frontier are there (rounded to 0.1 points); 3 frontier points of
24 February, 10 July and 6 November 2026 are not. The fits therefore use all 18 scores as read off the paper's own
figure, which carries them unrounded (they reproduce Table D1 to the printed digits); Kaplan's values agree within 0.05
points on the 15 points they share. The AECI itself is computed by Anthropic from benchmark results that are not public.

## Switches

- `--scores figure|mixed` (fit_constant, fit_rising, grid): all 18 scores from the figure (central), or Kaplan's rounded
  values for the 15 points it shares.
- `--start newest|fitted` (grid): projections restart at the newest point with the fitted slope (central) or continue
  the fitted path.
- `--spacing ends|mid` (grid): lambda values evenly spaced with both ends (central) or at the midpoints of equal cells.
- `--tag name` (grid): name of the output files `out/grid_<name>.csv` and `out/main_<name>.txt`.

## Results

`out/checks.txt` lists every comparison. The data gates on the main chain and all 12 rows of Table D1 and 36 cells of
Tables D2 and D3 are reproduced to the printed digits (one settled slope, 3,429 against 3,435 points a year, within 1 percent). The
share of the 216 cases at 300 by the end of 2028 is 148 of 216, 68.52 percent, against the printed 69 (within 4
percent, and it rounds to 69); the parts are 44.44 percent of the constant cases (printed 44) and 92.59 percent of the
rising cases (printed 94, within 4 percent, not to the printed digits); 81.5 percent of the rising cases explode
(printed 82, which on 108 cases can only be 89, not our 88). The three diagnostic runs give 147 to 149 of 216; the
run with lambda at the midpoints of equal cells gives 48, 101, 149 and 89 cases, all four printed shares to the digit,
so that spacing looks like the authors'. The central spacing was fixed before counting and is kept. Every choice the paper does not settle is in `out/choices.tsv`. Not built: the uneven-progress panel, the pacing
policies of Section 6 and the resampling of Section 7 (it needs Anthropic's 1,000 resamples, not public).

Two checks off the main chain miss and are left as found: the accelerations before and after October 2025 (-0.13 and
-0.18 under our reading, against 0.53 and 0.44; the paper does not say how they were computed), and the start of the
elasticity path at c = 8 (61 percent against 62).
