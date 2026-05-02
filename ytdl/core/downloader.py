from pathlib import Path
from typing import Callable, Optional
import yt_dlp

from ytdl.core.config import BASE_YDL_OPTS
from ytdl.utils.errors import DownloadError

def _run_download(opts: dict, urls: list[str]) -> None:
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download(urls)
    except Exception as e:
        raise DownloadError(f"Download failed: {str(e)}")

def download_video(
    url: str, 
    format_id: str, 
    output_dir: Path, 
    merge_format: Optional[str] = None,
    progress_hook: Optional[Callable] = None
) -> None:
    """Download a video, optionally merging with best audio."""
    audio_selector = "bestaudio"
    if merge_format == "mp4":
        audio_selector = "bestaudio[ext=m4a]/bestaudio"
    elif merge_format == "webm":
        audio_selector = "bestaudio[ext=webm]/bestaudio"
        
    opts = {
        **BASE_YDL_OPTS,
        'format': f"{format_id}+{audio_selector}/best",
        'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
    }
    
    if merge_format:
        opts['merge_output_format'] = merge_format
        
    if progress_hook:
        opts['progress_hooks'] = [progress_hook]
        
    _run_download(opts, [url])

def download_audio(
    url: str, 
    codec: str, 
    quality: str, 
    output_dir: Path,
    progress_hook: Optional[Callable] = None
) -> None:
    """Download audio and convert it using FFmpeg."""
    opts = {
        **BASE_YDL_OPTS,
        'format': 'bestaudio/best',
        'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': codec,
            'preferredquality': quality,
        }],
    }
    
    if progress_hook:
        opts['progress_hooks'] = [progress_hook]
        
    _run_download(opts, [url])

def download_playlist(
    url: str,
    format_string: str,
    output_dir: Path,
    merge_format: Optional[str] = None,
    postprocessors: Optional[list] = None,
    progress_hook: Optional[Callable] = None
) -> None:
    """Download a playlist."""
    opts = {
        **BASE_YDL_OPTS,
        'format': format_string,
        'outtmpl': str(output_dir / '%(playlist_index)s - %(title)s.%(ext)s'),
    }
    
    if merge_format:
        opts['merge_output_format'] = merge_format
        
    if postprocessors:
        opts['postprocessors'] = postprocessors
        
    if progress_hook:
        opts['progress_hooks'] = [progress_hook]
        
    _run_download(opts, [url])
