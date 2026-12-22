# when the rebuild is done: the lap in the page, the pictures, then the click tests
S=/tmp/claude-0/s/702872811153/scratchpad; cd $S/w_kh/a; rm -f after.done $S/w_kh/t/done $S/w_kh/t/*.log
until grep -q "chain finished" $S/w_kh/chain.log && [ -f shots_B.done ]; do sleep 1; done
export NODE_PATH=$(npm root -g)
(cd $S/w_kh/k; SITE=$S/w_kh/site timeout 170 node lap.js > lap.log 2>&1) & bash shots.sh A chR5 hp2 chX2 chL hpI sc & wait
touch after.done; SITE=$S/w_kh/site bash $S/w_kh/t/run.sh
