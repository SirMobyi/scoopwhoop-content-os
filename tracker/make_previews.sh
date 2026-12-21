#!/bin/zsh
# Small previews for the tracker page. Run from content-os/ after re-rendering. Output: tracker/previews/
set -e
mkdir -p tracker/previews; P=tracker/previews; rm -f $P/*(N)
st(){ local i=1; for f in out/$2/slide*.png; do ffmpeg -v error -y -i $f -vf scale=540:-2 -q:v 4 $P/$1-$i.jpg; i=$((i+1)); done; }
st s1 2026-12-15-love-and-war-trailer; st s2 ph-byline; st s3 ph-showbiz; st n1 ph-memes; st n2 ph-paneer; st n3 ph-listicle; st s4 ph-faceoff; st series ph-series
rl(){ ffmpeg -v error -y -i out/reels/$1.mp4 -vf "scale=$2:-2" -c:v libx264 -preset slow -crf 27 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $P/$1.mp4; ffmpeg -v error -y -ss $3 -i out/reels/$1.mp4 -frames:v 1 -vf "scale=$2:-2" -q:v 4 $P/$1.jpg; }
rl news-label 480 4; rl news-label-over 480 4; rl core 480 2; rl core-slide 480 2; rl original-opinion 480 5; rl original-jams 720 8; rl original-announcements 480 3; rl guess-who 480 5; rl guess-the 480 4; rl bidding-war 480 2; rl leave-the-room 480 6
rl bw-chakna-test 540 28
