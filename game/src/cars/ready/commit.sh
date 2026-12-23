#!/bin/sh
# sh commit.sh "message" id ... : rebuild cars.json and commit only these cars and this folder
cd "$(dirname "$0")/../../../.."; M="$1"; shift; P="game/src/cars/ready game/assets/cars/cars.json"; for i in "$@"; do P="$P game/src/cars/data/$i.json game/assets/cars/$i.glb"; done
for n in 1 2 3 4 5 6 7 8; do (cd game/src/cars && ../../../.venv/bin/python -m lib.manifest) && git add $P && git commit -q -m "$M

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Wj6QHQ3vwdRdBmxB6L4M1" -- $P && git log --oneline -1 && exit 0; sleep 3; done; exit 1
