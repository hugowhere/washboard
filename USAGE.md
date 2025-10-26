# Washboard Usage Guide

Complete guide for streaming videos over SSH using Washboard.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Installation](#installation)
3. [Basic Usage](#basic-usage)
4. [Advanced Usage](#advanced-usage)
5. [Examples](#examples)
6. [Troubleshooting](#troubleshooting)

## Quick Start

The fastest way to stream a video:

```bash
# On the machine with the video
ffmpeg -re -i video.mp4 -f mpegts - | ssh user@remote-host "ffplay -"
```

## Installation

### Prerequisites

1. **Python 3.7+**
2. **ffmpeg** (required on both machines)
3. **SSH access** to the remote machine

### Install ffmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Other systems:**
Visit https://ffmpeg.org/download.html

### Setup Washboard

```bash
# Clone or navigate to the repository
cd washboard

# Run setup script
./setup.sh

# Activate virtual environment
source venv/bin/activate
```

## Basic Usage

### Stream a Single Video

```bash
python washboard.py --video /path/to/video.mp4 --host user@192.168.1.100
```

### Stream All Videos from a Directory

```bash
python washboard.py --directory /path/to/videos --host user@remote-server
```

### Loop Through Videos Continuously

```bash
python washboard.py --directory /path/to/videos --host user@server --loop
```

## Advanced Usage

### Custom SSH Port

```bash
python washboard.py --video video.mp4 --host server.com --port 2222
```

### Custom Display Command

By default, Washboard uses `ffplay -` to display videos. You can customize this:

```bash
# Use VLC
python washboard.py --video video.mp4 --host user@server --display-cmd "vlc -"

# Use mpv
python washboard.py --video video.mp4 --host user@server --display-cmd "mpv -"

# Redirect to file
python washboard.py --video video.mp4 --host user@server --display-cmd "cat > /tmp/stream.ts"
```

### Verbose Mode

Get detailed logging information:

```bash
python washboard.py --video video.mp4 --host user@server --verbose
```

## Examples

### Example 1: Home Media Server

Stream movies from your media server to a TV connected device:

```bash
# On media server
python washboard.py --directory /media/movies --host pi@raspberrypi.local
```

### Example 2: Remote Presentation

Stream a presentation video to a remote conference room:

```bash
python washboard.py --video presentation.mp4 --host user@conference-room
```

### Example 3: Continuous Playlist

Create a looping playlist from a directory:

```bash
python washboard.py --directory /videos/playlist --host user@display --loop
```

### Example 4: Using Shell Scripts

Simple one-off streaming:

```bash
cd examples
./simple_stream.sh /path/to/video.mp4 user@remote-host
```

Stream entire directory:

```bash
cd examples
./directory_stream.sh /path/to/videos user@remote-host
```

## Troubleshooting

### Error: "ffmpeg is not installed"

**Solution:** Install ffmpeg on both the sending and receiving machines.

### Error: "Permission denied (publickey)"

**Solution:** Set up SSH key authentication:

```bash
# Generate SSH key if you don't have one
ssh-keygen -t rsa -b 4096

# Copy to remote host
ssh-copy-id user@remote-host
```

### Video is choppy or stuttering

**Solutions:**

1. **Reduce video quality:**
   Edit `washboard.py` and change the preset to `superfast` or `veryfast`

2. **Check network bandwidth:**
   ```bash
   # Test connection speed
   ssh user@remote-host "cat /dev/zero" | pv > /dev/null
   ```

3. **Use lower resolution:**
   Add scaling to ffmpeg command in `washboard.py`:
   ```python
   '-vf', 'scale=1280:720',  # Add this to ffmpeg_cmd
   ```

### Audio/Video out of sync

**Solution:** Add buffering on the receiving end:

```bash
python washboard.py --video video.mp4 --host user@server \
    --display-cmd "ffplay -fflags nobuffer -flags low_delay -framedrop -"
```

### Connection keeps dropping

**Solutions:**

1. **Enable SSH keep-alive:**
   Add to `~/.ssh/config`:
   ```
   Host *
       ServerAliveInterval 60
       ServerAliveCountMax 3
   ```

2. **Use TCP keep-alive:**
   ```bash
   ssh -o ServerAliveInterval=60 user@remote-host
   ```

### No audio on remote machine

**Solution:** Ensure the remote machine has audio output configured:

```bash
# Test audio on remote machine
ssh user@remote-host "speaker-test -t wav -c 2"
```

### High CPU usage

**Solution:** Use hardware acceleration if available:

Edit the ffmpeg command in `washboard.py` to use hardware encoding:

```python
# For NVIDIA GPU
'-c:v', 'h264_nvenc',

# For Intel Quick Sync
'-c:v', 'h264_qsv',

# For AMD
'-c:v', 'h264_amf',
```

## Network Requirements

### Bandwidth Recommendations

- **SD (480p):** ~1-2 Mbps
- **HD (720p):** ~3-5 Mbps
- **Full HD (1080p):** ~5-8 Mbps
- **4K:** ~15-25 Mbps

### Latency Considerations

- **LAN:** Near-instant playback
- **WAN (< 50ms):** Good experience
- **WAN (50-100ms):** Acceptable with buffering
- **WAN (> 100ms):** May experience delays

## Security Notes

1. **Always use SSH keys** instead of passwords for automation
2. **Limit SSH access** using `/etc/ssh/sshd_config`
3. **Use firewall rules** to restrict connections
4. **Consider VPN** for streaming over the internet

## Performance Tips

1. **Use wired connections** instead of WiFi when possible
2. **Close unnecessary applications** on both machines
3. **Use appropriate video quality** for your network
4. **Enable hardware acceleration** when available
5. **Monitor network usage** with tools like `iftop` or `nethogs`

## Supported Video Formats

- MP4 (`.mp4`, `.m4v`)
- AVI (`.avi`)
- MKV (`.mkv`)
- MOV (`.mov`)
- FLV (`.flv`)
- WMV (`.wmv`)
- WebM (`.webm`)

## Contributing

If you encounter issues or have suggestions, please open an issue on GitHub.
