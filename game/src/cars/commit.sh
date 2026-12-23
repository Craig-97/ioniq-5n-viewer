#!/bin/sh
# sh commit.sh "message" path... : commits the given paths (from this folder) and the shared code; retries while the index is locked
cd "$(dirname "$0")"; m="$1"; shift; P="lib measured README.md commit.sh ../../assets/cars/cars.json $*"
for i in 1 2 3 4 5 6; do git add $P && git commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Wj6QHQ3vwdRdBmxB6L4M1" -- $P && git log --oneline -1 && exit 0; sleep 3; done; exit 1
