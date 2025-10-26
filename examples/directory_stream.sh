#!/bin/bash
# Example: Stream all videos from a directory

# Configuration
VIDEO_DIR="${1:-./videos}"
REMOTE_HOST="${2:-user@localhost}"

# Check if directory exists
if [ ! -d "$VIDEO_DIR" ]; then
    echo "Error: Directory '$VIDEO_DIR' not found"
    echo "Usage: $0 <video_directory> [remote_host]"
    exit 1
fi

echo "Streaming all videos from $VIDEO_DIR to $REMOTE_HOST"

# Stream each video file in the directory
for video in "$VIDEO_DIR"/*.{mp4,avi,mkv,mov}; do
    # Skip if no files match
    [ -e "$video" ] || continue

    echo "Now streaming: $(basename "$video")"

    ffmpeg -re -i "$video" -f mpegts -c:v libx264 -preset ultrafast -tune zerolatency -c:a aac -b:a 128k - | \
        ssh "$REMOTE_HOST" "ffplay -autoexit -"

    echo "Finished: $(basename "$video")"
done

echo "All videos streamed!"
