#!/bin/zsh
# Graded working copies for a Bidding War cut: log clip -> Rec.709 through the LUT, 25 fps, with the separate recorder's sound laid in sync.
# usage: grade_segments.sh <log.mp4> <audio.wav> <offset: camera time minus audio time, s> <lut.cube> <outdir> start-end [start-end ...]   (times on the AUDIO clock)
log=$1; wav=$2; off=$3; lut=$4; out=$5; shift 5
for r in $@; do a=${r%-*}; b=${r#*-}; d=$((b-a))
  ffmpeg -v error -y -hwaccel videotoolbox -ss $((a+off)) -t $d -i "$log" -ss $a -t $d -i "$wav" -map 0:v -map 1:a \
    -vf "fps=25,format=gbrp16le,lut3d='$lut':interp=tetrahedral,format=yuv420p" -c:v hevc_videotoolbox -b:v 45M -tag:v hvc1 -c:a aac -b:a 256k "$out/seg_$a.mp4" && echo "seg_$a.mp4 $d s"
done
