S=/tmp/claude-0/s/702872811153/scratchpad; cd $S/w_kh/t
(timeout 170 node $S/w_out/src/clickO.js p_ 390 844 > p.log 2>&1; echo "exit $?" >> p.log; timeout 170 node $S/w_gfx/src/clickE1.js > e.log 2>&1; echo "exit $?" >> e.log; timeout 170 node $S/w_gfx/src/clickB.js > b.log 2>&1; echo "exit $?" >> b.log) &
(timeout 170 node $S/w_out/src/clickO.js d_ 1280 800 > d.log 2>&1; echo "exit $?" >> d.log; timeout 170 node $S/w_gfx/src/clickD1.js > d1.log 2>&1; echo "exit $?" >> d1.log) &
wait; echo done > done
