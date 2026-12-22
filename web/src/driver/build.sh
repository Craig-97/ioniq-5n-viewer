#!/bin/sh
# Builds out/driver.glb from the CC0 MakeHuman files in mh/. DW: folder for everything in between (300 MB).
set -e; cd "$(dirname "$0")"; export DW="${DW:-/tmp/driver_build}"; mkdir -p "$DW/k" "$DW/mh" "$DW/pics"; cp mh/* "$DW/mh/"; P="${PYTHON:-../../../.venv/bin/python}"
[ -f "$DW/k/cabin.npz" ] || $P car.py
[ -f "$DW/k/pattern.npz" ] || $P pattern.py
[ -f "$DW/k/drape_f1.npz" ] || NAME=f1 KEYS=-100,-75,-50,-25,0,25,50,75,100 CB=6e-4 CB2=1e-2 MUB=.10 SUB=40 SLL=.16 SLU=.12 TOR=.045 STEP=24 HOLD=14 SIT=80 REST=50 $P drape.py
$P -c "import numpy as np,os; K=os.environ['DW']+'/k/'; a=np.load(K+'drape_f1.npz'); k=int(np.where(a['keys']==0)[0][0]); np.savez(K+'drape_f1o.npz',P=a['P'][k:k+1],B=a['B'][k:k+1],keys=a['keys'][k:k+1],Q=a['Q'])"
[ -f "$DW/k/drape_u1.npz" ] || NAME=u1 UP=f1o LEVEL=1 KEYS=0 HOLD=24 MUB=.10 SLL=.16 SLU=.12 TOR=.045 SUB=40 CB=2e-4 CB2=6e-3 $P drape.py
$P suit_uv.py; $P suit.py; $P hands.py; $P boots.py; $P helmet.py; $P belt.py; $P kit.py; $P export.py
