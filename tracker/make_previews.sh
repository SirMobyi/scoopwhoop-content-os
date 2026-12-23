#!/bin/zsh
# Template previews for the dashboard's format cards. They ship with the repository, so placeholder photos and drawn players only: never shoot
# footage. Silent, because the show kits' music and effects are not ours to hand out. Run from content-os/ after a template changes.
# A template that has not been rendered on this machine keeps the preview it came with. Previews of real pieces are piece-* files made by build.py.
set -e
P=tracker/previews; mkdir -p $P
st(){ local s=(out/$2/slide*.png(N)) i=1; (( $#s )) || { echo "kept $1"; return 0; }; for f in $s; do ffmpeg -v error -y -i $f -vf scale=540:-2 -q:v 4 $P/$1-$i.jpg; i=$((i+1)); done; }
st s1 2026-12-15-love-and-war-trailer; st s2 ph-byline; st s3 ph-showbiz; st n1 ph-memes; st n2 ph-paneer; st n3 ph-listicle; st s4 ph-faceoff; st series ph-series
rl(){ local r=out/reels/$1.mp4; [[ -f $r ]] || { echo "kept $1"; return 0; }
  ffmpeg -v error -y -i $r -an -vf "scale=$2:-2" -c:v libx264 -preset slow -crf 29 -pix_fmt yuv420p -movflags +faststart $P/$1.mp4; ffmpeg -v error -y -ss $3 -i $r -frames:v 1 -vf "scale=$2:-2" -q:v 4 $P/$1.jpg; }
rl news-label 480 4; rl news-label-over 480 4; rl core 480 2; rl core-slide 480 2; rl original-opinion 480 5; rl original-jams 720 8; rl original-announcements 480 3; rl guess-who 480 5; rl guess-the 480 4; rl bidding-war 480 2; rl leave-the-room 480 6
[[ -f assets/placeholders/SOURCES.tsv ]] && cp assets/placeholders/SOURCES.tsv $P/SOURCES.tsv || true
