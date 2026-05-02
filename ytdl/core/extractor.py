from dataclasses import dataclass
from typing import Any, Optional
import yt_dlp

from ytdl.core.config import BASE_YDL_OPTS
from ytdl.utils.errors import ExtractionError

@dataclass
class VideoInfo:
    id: str
    title: str
    uploader: str
    duration: Optional[int]
    formats: list[dict]
    url: str

@dataclass
class PlaylistInfo:
    id: str
    title: str
    uploader: str
    entries: list[dict]
    url: str

def extract_info(url: str) -> VideoInfo | PlaylistInfo:
    """
    Extract metadata for a URL. Detects if it's a playlist or video.
    """
    opts = {**BASE_YDL_OPTS, 'extract_flat': 'in_playlist', 'skip_download': True}
    
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if not info:
                raise ExtractionError(f"Could not extract info for {url}")
                
            _type = info.get('_type', 'video')
            
            if _type == 'playlist' or 'entries' in info:
                return PlaylistInfo(
                    id=info.get('id', 'unknown'),
                    title=info.get('title', 'Unknown Playlist'),
                    uploader=info.get('uploader', 'Unknown Channel'),
                    entries=list(info.get('entries', [])),
                    url=url
                )
            else:
                return VideoInfo(
                    id=info.get('id', 'unknown'),
                    title=info.get('title', 'Unknown Video'),
                    uploader=info.get('uploader', 'Unknown Channel'),
                    duration=info.get('duration'),
                    formats=info.get('formats', []),
                    url=url
                )
    except Exception as e:
        raise ExtractionError(f"Extraction failed: {str(e)}")
