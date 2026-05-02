import os
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe

# Resolve the packaged FFmpeg binary from imageio_ffmpeg
_ffmpeg_exe = get_ffmpeg_exe()
FFMPEG_DIR = os.path.dirname(_ffmpeg_exe)

# Default output directory — resolves to the user's system Downloads folder
DEFAULT_DOWNLOAD_DIR = Path.home() / "Downloads"

# Base yt-dlp options shared across operations
BASE_YDL_OPTS = {
    'ffmpeg_location': _ffmpeg_exe,
    'quiet': True,
    'no_warnings': True,
    'noprogress': True, # We handle progress via hooks
    'color': 'no_color', # Disable ANSI codes so GUI text is clean
}

# Supported audio conversion formats
AUDIO_FORMATS = ['mp3', 'm4a', 'wav', 'flac']
