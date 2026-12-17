# Improvement of "Recursive Self-Improvement and the Pace of AI Progress" (Jones, Hermle, Jones, Korinek, Tonetti and McCrory)

The Anthropic Institute Working Paper 2026-04, 10 December 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 16 December 2026. It holds code and our results, not the input files: they are public, and
`improved/inputs/SOURCES.txt` gives their addresses and hashes.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: what the authors published (a working paper, no code, no data) and where we searched | the authors published no code |
| `improved/` | Python code written from the paper: it reads the capability scores off the paper's Figure 1, checks them against public chart data, fits the authors' model and simulates the 216 cases behind the main result; our outputs; the list of choices; every comparison with the printed numbers | the census project |

## Getting the inputs

Two public files go in `improved/inputs/` (addresses and sha256 in `improved/inputs/SOURCES.txt`):

- `paper.pdf`: the working paper, downloaded from https://www.anthropic.com/research/working-papers/2026-04 and saved
  under that name;
- `kaplan-page.html`: the page source of Kaplan (2026), https://www.anthropic.com/research/measuring-capabilities-pacing-frontier,
  which holds public chart data for 15 of the 18 capability scores.

Input growth and the parameter values are typed in the code as the paper prints them.

## Running

Python 3 with numpy, scipy and PyMuPDF. From `improved/`:

    sh run_all.sh

It runs five scripts (with a shared module) in about one minute and writes `out/checks.txt`, the comparison with every number the paper prints.

The census project ran this command again from this repository's copy, with both inputs downloaded afresh (same sha256
as listed): every output file came out byte for byte the same.
