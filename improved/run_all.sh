#!/bin/sh
# Runs the whole chain from the saved inputs. From this folder: sh run_all.sh  (about one minute)
set -e
cd "$(dirname "$0")"
python3 code/read_figure.py > out/read_figure_log.txt
python3 code/fit_constant.py --scores figure > out/fit_constant_log.txt
python3 code/fit_constant.py --scores mixed > out/fit_constant_mixed_log.txt
python3 code/fit_rising.py --scores figure > out/fit_rising_log.txt
python3 code/grid.py --tag central
python3 code/grid.py --start fitted --tag diag_start_fitted > /dev/null
python3 code/grid.py --scores mixed --tag diag_scores_mixed > /dev/null
python3 code/grid.py --spacing mid --tag diag_spacing_mid > /dev/null
python3 code/checks.py > /dev/null
echo "done: out/checks.txt"
