#!/bin/sh
# puts the new track into the private copy of the page
S=/tmp/claude-0/s/702872811153/scratchpad; cd /home/user/ioniq5n-seat/web/src/knockhill; O=$S/w_kh/out; A=$S/w_kh/site/assets
/home/user/ioniq5n-seat/.venv/bin/python pack_light.py $O/c0.bin $S/w_kh/gi $A/circuit.bin
cp $O/circuit_atlas.jpg $O/gl_atlasn.jpg $O/circuit_class.jpg $O/circuit_land.jpg $O/circuit_near.jpg $A/; cp $S/w_kh/gi/gl_*.jpg $A/
/home/user/ioniq5n-seat/.venv/bin/python -c "
from PIL import Image; Image.open('$O/circuit_road.jpg').save('$A/circuit_road.jpg',quality=75,subsampling=0,optimize=True)"
ls -la $A/circuit_road.jpg | awk '{print $5,$9}'
