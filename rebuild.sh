#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
if [[ ${1:-} == --full ]]; then
  # Run in a new output tree to preserve archived results.
  dir=$(mktemp -d)
  echo "New calculation in $dir"
  mkdir -p "$dir"/{onehit,cross,bauer,rank}
  for d in onehit cross bauer rank; do cp "$d"/*.{py,cpp} "$dir/$d"; done
  cp cross/{lab.json,template} "$dir/cross"
  cp rank/{catalog.json,template,lab.json} "$dir/rank"
  cp bauer/template "$dir/bauer"
  cd "$dir"
  (cd onehit && python one.py)
  mkdir bauer/runs
  cp onehit/runs/32.npz bauer/runs/
  (cd bauer && python study.py && python proxy.py && python report.py)
  (cd cross && python run.py && python analyze.py && python build.py)
  cp -r onehit/runs rank/
  cp bauer/{bench,sweep}.npy cross/{0,1}.npz rank/
  (cd rank && python motor.py && python adult.py && python extend.py && python stress.py)
fi
cd rank
python score.py
python build.py
echo "Report at $PWD/Helmet-screen.html"
