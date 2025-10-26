# Washboard - SSH Video Streaming

Stream video files from one machine's directory to a monitor connected via SSH.

## Features

- Stream video files over SSH connection
- Monitor a directory for video files
- Support for multiple video formats (mp4, avi, mkv, mov, etc.)
- Efficient streaming using ffmpeg
- Simple command-line interface

## Requirements

- Python 3.7+
- ffmpeg
- SSH access to the remote machine

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Server Mode (Machine with videos)

Stream a video file to a remote machine:

```bash
python washboard.py server --video /path/to/video.mp4 --host user@remote-host
```

Stream all videos from a directory:

```bash
python washboard.py server --directory /path/to/videos --host user@remote-host
```

### Client Mode (Machine receiving the stream)

Receive and display the video stream:

```bash
python washboard.py client --port 8888
```

### Direct Pipe Mode

For simple use cases, pipe video directly through SSH:

```bash
# On the sending machine
ffmpeg -re -i video.mp4 -f mpegts - | ssh user@remote-host "ffplay -"
```

## Architecture

The tool works in two modes:

1. **Tunnel Mode**: Creates an SSH tunnel and streams video through it using ffmpeg
2. **Pipe Mode**: Directly pipes video data through SSH for immediate playback

## License

MIT
