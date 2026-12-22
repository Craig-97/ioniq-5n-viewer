#!/bin/bash
# build.sh [work folder]   builds ../../site/assets/car.glb from the measured data (about 4 minutes); everything in between goes to the work folder
set -e; H=$(cd "$(dirname "$0")" && pwd); W=${1:-$(mktemp -d)}; P=${PY:-$H/../../../.venv/bin/python}; mkdir -p "$W"; cp "$H"/*.py "$H"/*.json "$H"/*.pkl "$H"/*.npy "$W"; cd "$W"
run() { echo "== $1"; $P "$1.py" > "log_$1.txt" 2>&1 || { tail -5 "log_$1.txt"; exit 1; }; }
run patches                                                        # skin through the measured lines and outlines -> skin.pkl
for f in despike side front rear glass mirror sill under; do run $f; done
for f in wheel wipers; do run $f; done                               # p_apron.pkl (black strip between dash and windscreen) is stored: dashedge.py and apron.py make it from an existing car.glb and v/cabin_fit.glb
SRC="$H/.." OUT="${OUT:-$H/../../site/assets/car.glb}" $P export_car.py > log_export.txt 2>&1; tail -1 log_export.txt
