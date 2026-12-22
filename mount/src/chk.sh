#!/bin/bash
# build each part named and print only what matters
cad=$(ls ~/.cache/cad.*|head -1); R=/home/user/ioniq5n-seat/mount/c71960c1-5c25-4db6-88a4-2c955dc85a08
for p in "$@"; do echo "=== $p"; $cad $R/project --only $p.part --view iso,under,front,right --picture $R/look_$p.png 2>&1 | grep -v "^Names and\|^This run\|^Stamp\|masses above\|^If you have\|^WARNING The person\|^WARNING This wrote\|^Picture\|^Wrote" | cut -c1-420; done
