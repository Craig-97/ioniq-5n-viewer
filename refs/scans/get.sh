#!/bin/bash
# get.sh DIR PATH... : fetch files named as in the MANIFESTs of the CC0 mirror, check the SHA-256
D=$1; shift; mkdir -p "$D"; R=https://raw.githubusercontent.com/zuujis-cc0
for p in "$@"; do f=$(grep -lF "$p	" catalog/man_*.tsv | head -1); [ -z "$f" ] && { echo "?? $p"; continue; }; r=$(basename "$f" .tsv); r=${r#man_}; s=$(grep -hF "$p	" "$f" | head -1 | cut -f3)
 ( curl -sS --retry 3 -m 500 -f -o "$D/$(basename $p)" "$R/$r/main/$p"; [ "$(sha256sum "$D/$(basename $p)" | cut -d' ' -f1)" = "$s" ] && echo "ok $r/$p" >> SOURCES.txt || echo "BAD $p" ) & while [ $(jobs -r | wc -l) -ge 6 ]; do sleep .2; done; done; wait
