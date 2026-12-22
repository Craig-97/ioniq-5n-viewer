#!/bin/bash
cad=$(ls ~/.cache/cad.*|head -1); R=/home/user/ioniq5n-seat/mount/c71960c1-5c25-4db6-88a4-2c955dc85a08
$cad $R/project "$@" 2>&1 | grep -v "^Names and\|^This run\|^Stamp\|masses above\|^If you have\|^WARNING The person\|^WARNING This wrote\|^WARNING If you've" | cut -c1-600
