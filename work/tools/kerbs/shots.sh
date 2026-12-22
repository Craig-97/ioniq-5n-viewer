# shots.sh OUT names.. : pictures in the background, one browser per four
S=/tmp/claude-0/s/702872811153/scratchpad; cd $S/w_kh/a; export SITE=${SITE:-$S/w_kh/site} NODE_PATH=$(npm root -g) POSES=$S/w_kh/a/cams.json WIDE=1; o=$1; shift; rm -f shots_$o.done; node $S/w_gfx/src/still.js $o "$@" > shots_$o.log 2>&1; touch shots_$o.done
