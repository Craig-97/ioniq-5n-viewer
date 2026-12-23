#!/bin/sh
# commit only this folder and its results; retries while the index is locked
cd "$(dirname "$0")/../../.."
for i in 1 2 3 4 5 6; do git add game/src/cars game/assets/cars && git commit -q -m "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_012Wj6QHQ3vwdRdBmxB6L4M1" -- game/src/cars game/assets/cars && git log --oneline -1 && exit 0; sleep 3; done; exit 1
