#!/bin/bash
# one file at a time, spaced out, so the site is not hammered
cd /data/workspace/shunya/originals/wm
get(){ [ -s "$1.jpg" ] && return; for k in 1 2 3 4 5; do curl -s -f -L -m 60 -A "generic-research-client/1.0" -o "$1.tmp" "https://commons.wikimedia.org/wiki/Special:FilePath/$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$2")" && mv "$1.tmp" "$1.jpg" && echo "ok $1" && break; sleep 8; done; sleep 4; }
get scholar "Mir Sayyid Ali - Portrait of a Young Indian Scholar.jpg"
for n in 16 12 15 13 11 14; do get ell$n "Oriental Scenery Part 6 Fig $n.jpg"; done
