cd /tmp/claude-0/s/702872811153/scratchpad/yt_2026
for v in "$@"; do for k in maxresdefault maxres1 maxres2 maxres3 hq1 hq2 hq3; do echo "$v $k"; done; done | xargs -P 14 -L 1 sh -c 'curl -s -f -m 20 -o "$0@$1.jpg" "https://i.ytimg.com/vi/$0/$1.jpg" || rm -f "./$0@$1.jpg"'
