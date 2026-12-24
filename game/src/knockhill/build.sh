#!/bin/sh
# Rebuilds the track from the prepared data (track.npz etc. in $KH) and puts it into game/assets, or into the site folder named in $SITE
# letters: l lap from the survey, g ground, p plants, t maps, a atlas, m mesh, i stored light (about 80 s with JOBS=3)
set -e; cd "$(dirname "$0")"; PY=../../../.venv/bin/python; K=${KH:-/tmp/claude-0/s/702872811153/scratchpad/w_track/kh/}; O=${OUT:-${K}out}; G=$O/gi; A=${SITE:-../..}/assets; mkdir -p "$G"
case "$1" in *l*) $PY line.py; $PY track.py; $PY raceline.py; cp ${K}origin.npy ${K}track.npz data/;; esac
case "$1" in *a*) $PY tex_misc.py $O atlas; $PY atlas2.py $O;; esac
case "$1" in *g*) $PY ground.py;; esac
case "$1" in *p*) $PY place.py;; esac
case "$1" in *t*) $PY tex_maps.py $O;; esac
case "$1" in *m*) $PY props.py $O/c0.bin $O/circuit_atlas.json;; esac
case "$1" in *i*) JOBS=${JOBS:-3} $PY gi.py $O/c0.bin $O/circuit_atlas.jpg $G;; esac
$PY pack_light.py $O/c0.bin $G $A/circuit.bin
[ -f ${SITE:-x}/barriers.json ] && $PY pit_json.py $A/pit.json $SITE/barriers.json
$PY roam_json.py $A/roam.json
cp $O/circuit_atlas.jpg $O/gl_atlasn.jpg $O/circuit_class.jpg $O/circuit_land.jpg $O/circuit_near.jpg $G/gl_*.jpg $A/
$PY -c "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2],quality=75,subsampling=0,optimize=True)" $O/circuit_road.jpg $A/circuit_road.jpg
