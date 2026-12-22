#!/bin/sh
# build.sh LETTERS: g ground, p plants, t maps, a atlas, m mesh, i light; then into the test page
S=/tmp/claude-0/s/702872811153/scratchpad; cd /home/user/ioniq5n-seat/web/src/knockhill; PY=/home/user/ioniq5n-seat/.venv/bin/python; O=$S/w_kh/out; L=$1; set -e
q(){ grep -v "dropped\|round" | tail -${2:-3}; }
case $L in *a*) $PY tex_misc.py $O atlas; $PY atlas2.py $O;; esac
case $L in *g*) $PY ground.py | q;; esac
case $L in *p*) $PY place.py | q;; esac
case $L in *t*) $PY tex_maps.py $O | q & ;; esac
case $L in *m*) $PY props.py $O/c0.bin $O/circuit_atlas.json | q;; esac
case $L in *i*) JOBS=${JOBS:-3} $PY gi.py $O/c0.bin $O/circuit_atlas.jpg $S/w_kh/gi | q;; esac
wait; $S/w_gfx/src/pack.sh
