S=/tmp/claude-0/s/702872811153/scratchpad; cd $S/w_kh/a; rm -f after.done $S/w_kh/t/done $S/w_kh/t/*.log; export SITE=$S/w_kh/site NODE_PATH=$(npm root -g)
bash shots.sh A hp2 hpI; touch after.done; bash $S/w_kh/t/run.sh
