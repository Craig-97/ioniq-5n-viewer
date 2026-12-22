#!/bin/bash
# strength.sh TEST...: solve tests side by side on copies of the design
S=/tmp/claude-0/s/702872811153/scratchpad/m/pj; P=/home/user/ioniq5n-seat/mount/c71960c1-5c25-4db6-88a4-2c955dc85a08; cad="$(ls ~/.cache/cad.*|head -1)"
for t in "$@"; do rm -rf $S/$t; mkdir -p $S/$t; ln -s $P/artifact-type $S/$t/artifact-type; cp -r $P/project $S/$t/project; (cd $S/$t/project; timeout 100 $cad . --test $t > ../out.txt 2>&1) & done; wait
for t in "$@"; do echo "== $t"; grep -E "Clamp \"|Force \"|FAIL|PASS|pass|Strength|fails first|NO ANSWER|ERROR|bear roughly|ROUGH|moves at most|Deflection" $S/$t/out.txt | grep -v "If this FAIL" | cut -c1-420; done
