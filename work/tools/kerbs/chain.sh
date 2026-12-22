S=/tmp/claude-0/s/702872811153/scratchpad; cd /home/user/ioniq5n-seat/web/src/knockhill; PY=/home/user/ioniq5n-seat/.venv/bin/python; O=$S/w_kh/out
$PY ground.py; $PY place.py; $PY tex_maps.py $O & $PY props.py $O/c0.bin $O/circuit_atlas.json; JOBS=3 $PY gi.py $O/c0.bin $O/circuit_atlas.jpg $S/w_kh/gi; wait; $S/w_gfx/src/pack.sh; echo chain finished
