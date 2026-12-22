S=/tmp/claude-0/s/702872811153/scratchpad; cd $S/w_kh/a; export SITE=$S/w_kh/site NODE_PATH=$(npm root -g); rm -f a4.done $S/w_kh/t/done $S/w_kh/t/*.log
until [ -f after.done ]; do sleep 1; done
cp shots_A.log shots_A1.log
(cd $S/w_kh/k; timeout 170 node lap.js > lap.log 2>&1) & bash shots.sh A chX2 chR5 chL sc t1 & wait; touch a4.done; bash $S/w_kh/t/run.sh
