#!/bin/bash
# Example: Receive and display a video stream
# Run this on the remote machine to receive the stream

echo "Waiting for video stream..."
echo "Press 'q' to quit playback"
echo ""

# Use ffplay to receive and display the stream from stdin
# This should be run on the receiving end
ffplay -i -
