#!/usr/bin/env python3
"""
Washboard - SSH Video Streaming Tool

Stream video files from one machine to another via SSH connection.
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path
from typing import List, Optional


class VideoStreamer:
    """Handle video streaming over SSH."""

    SUPPORTED_FORMATS = {'.mp4', '.avi', '.mkv', '.mov', '.flv', '.wmv', '.webm', '.m4v'}

    def __init__(self, verbose: bool = False):
        self.verbose = verbose

    def log(self, message: str):
        """Print log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[INFO] {message}")

    def check_dependencies(self) -> bool:
        """Check if required dependencies are installed."""
        try:
            # Check for ffmpeg
            subprocess.run(['ffmpeg', '-version'],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         check=True)
            self.log("ffmpeg found")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("Error: ffmpeg is not installed. Please install ffmpeg.", file=sys.stderr)
            return False

    def find_videos(self, directory: Path) -> List[Path]:
        """Find all video files in the specified directory."""
        videos = []
        for ext in self.SUPPORTED_FORMATS:
            videos.extend(directory.glob(f'*{ext}'))
            videos.extend(directory.glob(f'*{ext.upper()}'))
        return sorted(videos)

    def stream_video_ssh(self, video_path: Path, ssh_host: str, ssh_port: int = 22,
                        ssh_user: Optional[str] = None, display_cmd: str = "ffplay -"):
        """
        Stream a video file to a remote machine via SSH.

        Args:
            video_path: Path to the video file
            ssh_host: SSH host (can include user@host format)
            ssh_port: SSH port number
            ssh_user: SSH username (if not included in ssh_host)
            display_cmd: Command to run on remote machine to display video
        """
        if not video_path.exists():
            print(f"Error: Video file not found: {video_path}", file=sys.stderr)
            return False

        # Construct SSH target
        if ssh_user and '@' not in ssh_host:
            ssh_target = f"{ssh_user}@{ssh_host}"
        else:
            ssh_target = ssh_host

        self.log(f"Streaming {video_path.name} to {ssh_target}")

        # Build ffmpeg command to read and stream video
        ffmpeg_cmd = [
            'ffmpeg',
            '-re',  # Read input at native frame rate
            '-i', str(video_path),
            '-f', 'mpegts',  # Output format: MPEG-TS (good for streaming)
            '-c:v', 'libx264',  # Video codec
            '-preset', 'ultrafast',  # Fast encoding
            '-tune', 'zerolatency',  # Low latency
            '-c:a', 'aac',  # Audio codec
            '-b:a', '128k',  # Audio bitrate
            '-'  # Output to stdout
        ]

        # Build SSH command
        ssh_cmd = [
            'ssh',
            '-p', str(ssh_port),
            ssh_target,
            display_cmd
        ]

        try:
            # Start ffmpeg process
            ffmpeg_process = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE if not self.verbose else None
            )

            # Start SSH process
            ssh_process = subprocess.Popen(
                ssh_cmd,
                stdin=ffmpeg_process.stdout,
                stderr=subprocess.PIPE if not self.verbose else None
            )

            # Allow ffmpeg to receive SIGPIPE if ssh exits
            ffmpeg_process.stdout.close()

            # Wait for processes to complete
            ssh_process.wait()
            ffmpeg_process.wait()

            if ssh_process.returncode == 0:
                self.log(f"Successfully streamed {video_path.name}")
                return True
            else:
                print(f"Error: SSH process exited with code {ssh_process.returncode}",
                      file=sys.stderr)
                return False

        except KeyboardInterrupt:
            self.log("Streaming interrupted by user")
            ffmpeg_process.terminate()
            ssh_process.terminate()
            return False
        except Exception as e:
            print(f"Error during streaming: {e}", file=sys.stderr)
            return False

    def stream_directory(self, directory: Path, ssh_host: str, ssh_port: int = 22,
                        ssh_user: Optional[str] = None, loop: bool = False):
        """
        Stream all videos from a directory to a remote machine.

        Args:
            directory: Directory containing video files
            ssh_host: SSH host
            ssh_port: SSH port
            ssh_user: SSH username
            loop: Whether to loop through videos continuously
        """
        videos = self.find_videos(directory)

        if not videos:
            print(f"No video files found in {directory}", file=sys.stderr)
            return False

        self.log(f"Found {len(videos)} video(s)")

        while True:
            for video in videos:
                success = self.stream_video_ssh(
                    video, ssh_host, ssh_port, ssh_user
                )
                if not success and not loop:
                    return False

            if not loop:
                break

            self.log("Looping back to start...")

        return True


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Washboard - Stream videos over SSH',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Stream a single video
  %(prog)s --video movie.mp4 --host user@192.168.1.100

  # Stream all videos from a directory
  %(prog)s --directory /videos --host user@remote-server

  # Stream with custom SSH port
  %(prog)s --video video.mp4 --host server.com --port 2222

  # Loop through directory continuously
  %(prog)s --directory /videos --host user@server --loop
        """
    )

    parser.add_argument(
        '--video', '-v',
        type=Path,
        help='Path to a single video file to stream'
    )

    parser.add_argument(
        '--directory', '-d',
        type=Path,
        help='Path to directory containing videos to stream'
    )

    parser.add_argument(
        '--host', '-h',
        required=True,
        help='SSH host (format: [user@]hostname)'
    )

    parser.add_argument(
        '--port', '-p',
        type=int,
        default=22,
        help='SSH port (default: 22)'
    )

    parser.add_argument(
        '--user', '-u',
        help='SSH username (if not specified in --host)'
    )

    parser.add_argument(
        '--display-cmd',
        default='ffplay -',
        help='Command to display video on remote machine (default: ffplay -)'
    )

    parser.add_argument(
        '--loop', '-l',
        action='store_true',
        help='Loop through directory continuously'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.video and not args.directory:
        parser.error("Either --video or --directory must be specified")

    if args.video and args.directory:
        parser.error("Cannot specify both --video and --directory")

    # Create streamer
    streamer = VideoStreamer(verbose=args.verbose)

    # Check dependencies
    if not streamer.check_dependencies():
        sys.exit(1)

    # Stream video(s)
    try:
        if args.video:
            success = streamer.stream_video_ssh(
                args.video,
                args.host,
                args.port,
                args.user,
                args.display_cmd
            )
        else:
            success = streamer.stream_directory(
                args.directory,
                args.host,
                args.port,
                args.user,
                args.loop
            )

        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(130)


if __name__ == '__main__':
    main()
