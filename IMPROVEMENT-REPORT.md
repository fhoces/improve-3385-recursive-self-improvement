# Improvement report: Recursive Self-Improvement and the Pace of AI Progress

| | |
|---|---|
| Study | Recursive Self-Improvement and the Pace of AI Progress |
| Authors | Charles I. Jones, Johannes Hermle, Benjamin F. Jones, Anton Korinek, Christopher Tonetti and Peter McCrory, 2026 |
| Version used | The Anthropic Institute Working Paper 2026-04, 10 December 2026 (https://www.anthropic.com/research/working-papers/2026-04) |
| Census score before | 2 of 6: every step from the inputs to the 69 percent is described, but no code or data were published |
| Census score after | 5 of 6, confirmed by the project lead on 17 December 2026: code written by the census project from the paper, matches the main result (148 of 216 cases, 68.52 percent, against 69); marks "our code", "capability scores read off the authors' Figure 1, 15 checked against chart data posted by an Anthropic researcher who is not an author", "input growth and parameters taken as printed", "lambda grid and projection start ours" |
| Date | 16 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 8.80 dollars at list prices for the implementer (Opus 5.5: search, plan, code and checks); the coordinating agent's share (launch, rerun, filing) to be added |

## 1. Summary
The paper fits a model in which AI helps do AI research to Anthropic's version of the Epoch Capabilities Index (AECI),
and simulates it over 216 combinations of parameter values. Its main output is the share of those cases in which the
index, about 186 today, reaches 300 before 2029 with no pacing policy: 69 percent. The authors published no code and no
data. This repository reads the 18 capability scores off the paper's own figure, fits the model as the paper describes
it, and simulates the 216 cases: 148 of them reach 300 in time, 68.52 percent. The study moves from 2 to 5 of 6; the
level after was chosen by the implementer without the project lead and is to be confirmed.

## 2. What the authors published
A 45-page working paper with the equations, the fitting steps, Tables D1 to D3 of fitted values and the grid of cases.
No code, no data. The capability series is drawn in Figure 1 but not printed as numbers. Part of it (15 of 18 points,
rounded) is posted as chart data on a page by an Anthropic researcher who is not an author (Kaplan 2026). Places
searched on 16 December 2026, with what each returned, are in `original/README.md`; none held code or data of the
authors.

## 3. What was improved
`improved/code/read_figure.py` reads the 21 model markers of Figure 1 from the PDF's vector drawings, calibrated on the
axis tick strokes, and matches them to Kaplan's chart data. 18 markers are filled (the frontier points the paper fits)
and 3 hollow. `fit_constant.py` runs the data checks of the paper (two straight lines with a break, an exponential
trend, equation (10) with both parameters free) and the constant-elasticity fits of Table D1. `fit_rising.py` fits the
rising-elasticity system of Appendix B (Tables D2 and D3). `grid.py` simulates the 216 cases of the first two panels
of Figure 2 and counts those that reach 300 before 1 January 2029. `checks.py` writes every comparison with the paper.
`run_all.sh` runs the chain, with three diagnostic runs.

## 4. How it was checked
- The series: 18 filled and 3 hollow markers, as the paper says. 15 frontier and 2 hollow markers match a row of Kaplan's
  chart data within 2 days and 0.05 points. Three frontier points (24 February, 10 July and 6 November 2026) are not on
  Kaplan's chart and rest on the figure alone.
- The data checks: two-line slopes 15.28 and 32.28 points a year (printed 15.3 and 32.3), break on 3 October 2025 (same
  day), RMSE 1.363 (1.36); exponential trend RMSE 1.663 (1.66), average acceleration 0.479 (0.48); equation (10) free,
  a 0.566 and b -0.0036 (0.57 and -0.004), RMSE 1.662 (1.66); the 2026 trend reaches 254 at the end of 2028 and 300 in
  June 2030 (as printed).
- Table D1: 12 of 12 rows match to the printed digits (b, RMSE, date of infinity or settled slope). Tables D2 and D3:
  36 of 36 cells match (one settled slope 3,429 against 3,435 points a year, within 1 percent). 30 of the 36 cases reach
  infinity, as printed.
- The match rule was fixed before the grid was counted: the share within 4 percent of 69 (144 to 155 of 216 cases),
  with rounding to the printed digits reported beside it. Ours is 148 of 216, 68.52 percent: it passes both. The constant cases give 48 of 108, 44.44 percent
  (printed 44). The
  medians of the date of 300 are February 2029, January 2028 and June 2028, as printed.
- Misses, left as found: the rising cases give 92.59 percent against the printed 94 (within 4 percent, but it rounds to
  93); 88 of 108 rising cases explode against the printed 82 percent, which on 108 cases can only be 89; the elasticity
  path at c = 8 starts at 61 percent against 62; and, off the main chain, the accelerations before and after October
  2025 come out -0.13 and -0.18 under our reading against the printed 0.53 and 0.44 (the paper does not say how they
  were computed).
- Diagnostics: the fitted path continued instead of a restart at the newest point gives 147 of 216; Kaplan's rounded
  scores for the 15 points they share give 148; lambda at the midpoints of equal cells gives 149, with parts 48, 101
  and 89 that match all four printed shares (44, 94, 69 and 82 percent) to the digit. The midpoint spacing may be the
  authors'; the spacing with both ends was frozen before counting and is kept, and the verdict is the same under both.
- The census project ran the chain again from this repository's copy, with both inputs downloaded afresh (same sha256):
  every output file came out byte for byte the same.

## 5. What it does not do
It does not start from raw public data: the AECI is computed by Anthropic from benchmark results that are not public,
so the scores are read off the authors' figure. It does not build the uneven-progress panel of Figure 2, the pacing
policies of Section 6 (Table 1 rows other than the baseline) or the resampling of Section 7, which needs Anthropic's
1,000 resamples (not public). The project lead confirmed level 5 of 6 on 17 December 2026: the
scores read off the authors' figure count as printed inputs, and the fits that drive every one of the 216 cases are
computed here from those scores. Level 6 is out of reach for any rebuild: Models 2 to 7 in the authors' Figure 1 are
Anthropic's internal models, dated by internal release, so their benchmark results are not public.

## 6. Choices the paper does not state
All in `improved/out/choices.tsv`, each chosen without the project lead and to be confirmed. The ones that matter: the
18 scores are read off Figure 1 rather than taken from Kaplan's rounded values (the figure's values reproduce Table D1
to the printed digits; Kaplan's miss five cells by one month, 2 points a year or 0.01 in RMSE); the 36 and 12 values of lambda are evenly spaced on
[0.1, 1] with both ends (the paper gives only the range and the count); each projection restarts at the newest point,
186.3 on 10 November 2026, with the fitted slope there (as the notes to Figures 7 and 2 suggest); time is in years of
365.25 days; "by the end of 2028" means before 1 January 2029, so one rising case that reaches 300 about 8 hours into
2029 is not counted.

## 7. How to get the data
Two public files, with addresses and hashes in `improved/inputs/SOURCES.txt`: the working paper's PDF, downloaded from
https://www.anthropic.com/research/working-papers/2026-04 and saved as `improved/inputs/paper.pdf`, and the page source
of Kaplan (2026), saved as `improved/inputs/kaplan-page.html`. Both answered a plain script request on 16 December 2026.
Input growth and the parameter values are typed in the code from the paper. The repository holds no data.

## 8. How to run it
Python 3 (3.11 used) with numpy (1.26), scipy (1.13) and PyMuPDF (1.27). From `improved/`: `sh run_all.sh` (about one
minute). The switches of each script are in `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published and where we searched. `improved/code/`: five scripts and a shared module (`common.py`).
`improved/run_all.sh`: the chain. `improved/out/`: the fits (`constant_*.json`, `rising_tables_figure.json` and their
logs), the 216 cases of the central run and of three diagnostic runs (`grid_*.csv`, `main_*.txt`), the checks, the
choices and the search for the authors' files (`gate.txt`). `improved/inputs/`: the list of sources. The scores we read off
Figure 1 (`figure1_points.csv`) and the 18 points with Kaplan's values (`aeci_points.csv`) are written there by a run and
are not kept here, since they hold Kaplan's chart values.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.
