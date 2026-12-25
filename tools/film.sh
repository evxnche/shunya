#!/bin/bash
# Renders the film scene by scene, then joins it with the sound. usage: film.sh            all scenes
#                                                                      film.sh six flight  only these scenes, then join again
set -e; cd "$(dirname "$0")/.."; mkdir -p parts originals
[ -f originals/sound.wav ] || node tools/sound.mjs originals/sound.wav
S="intro:0:16 nine:16:24 eight:24:32 seven:32:40 six:40:48 five:48:56 four:56:64 three:64:72 two:72:80 one:80:88 zero:88:96 fuse:96:104 flight:104:114 title:114:128"
: > parts/list.txt
for s in $S; do IFS=: read n a b <<< "$s"; echo "file '$n.mp4'" >> parts/list.txt
  if [ $# = 0 ] || [[ " $* " == *" $n "* ]]; then echo "== $n"; INSTABOX_HEADLESS=1 node tools/render.mjs parts/$n.mp4 30 ${WORKERS:-4} $a $b | grep -v "^0/"; fi; done
ffmpeg -y -v error -f concat -safe 0 -i parts/list.txt -i originals/sound.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 20M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart shunya.mp4
ls -la shunya.mp4
