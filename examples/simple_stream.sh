#!/bin/bash
# Simple example: Stream a single video file

# Configuration
VIDEO_FILE="${1:-example.mp4}"
REMOTE_HOST="${2:-user@localhost}"

# Check if video exists
if [ ! -f "$VIDEO_FILE" ]; then
    echo "Error: Video file '$VIDEO_FILE' not found"
    echo "Usage: $0 <video_file> [remote_host]"
    exit 1
fi

echo "Streaming $VIDEO_FILE to $REMOTE_HOST"

# Simple one-liner using ffmpeg and ssh
ffmpeg -re -i "$VIDEO_FILE" -f mpegts -c:v libx264 -preset ultrafast -tune zerolatency -c:a aac -b:a 128k - | \
    ssh "$REMOTE_HOST" "ffplay -"
