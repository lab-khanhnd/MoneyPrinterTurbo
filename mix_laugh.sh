#!/bin/bash
# Usage: ./mix_laugh.sh input.mp4 output.mp4
# Chèn tiếng cười vào cuối video (5 giây cuối)
INPUT=$1
OUTPUT=$2
LAUGH="/Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo/resource/songs/sfx/haha-short.mp3"

DURATION=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$INPUT")
LAUGH_START=$(echo "$DURATION - 6" | bc)

ffmpeg -y -i "$INPUT" -i "$LAUGH" \
  -filter_complex "[1:a]adelay=${LAUGH_START}000|${LAUGH_START}000,volume=0.6[laugh];[0:a][laugh]amix=inputs=2:duration=first[aout]" \
  -map 0:v -map "[aout]" -c:v copy -c:a aac \
  "$OUTPUT" -loglevel quiet && echo "Done: $OUTPUT"
