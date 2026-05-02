import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class FormatInfo:
    format_id: str
    ext: str
    resolution: str
    width: Optional[int]
    height: Optional[int]
    vcodec: str
    acodec: str
    filesize: Optional[int]
    fps: Optional[int]

    @property
    def is_video(self) -> bool:
        return self.vcodec != 'none'

    @property
    def is_audio(self) -> bool:
        return self.acodec != 'none'

    @property
    def is_video_only(self) -> bool:
        return self.is_video and not self.is_audio

def parse_format(fmt: dict) -> FormatInfo:
    return FormatInfo(
        format_id=fmt.get('format_id', ''),
        ext=fmt.get('ext', ''),
        resolution=fmt.get('format_note') or fmt.get('resolution', 'unknown'),
        width=fmt.get('width'),
        height=fmt.get('height'),
        vcodec=fmt.get('vcodec', 'none'),
        acodec=fmt.get('acodec', 'none'),
        filesize=fmt.get('filesize') or fmt.get('filesize_approx'),
        fps=fmt.get('fps')
    )

def group_video_formats(formats: list[dict]) -> dict[str, list[FormatInfo]]:
    """Groups available video formats by resolution label (e.g., '1080p')."""
    grouped: dict[str, list[FormatInfo]] = {}
    
    for fmt_dict in formats:
        fmt = parse_format(fmt_dict)
        
        # Skip audio-only or storyboard/thumbnails
        if not fmt.is_video or (fmt.vcodec and 'storyboard' in fmt.vcodec.lower()):
            continue
            
        label = None
        if fmt.resolution and 'p' in fmt.resolution.lower():
            match = re.search(r'(\d+p)', fmt.resolution.lower())
            if match:
                label = match.group(1)
                
        if not label:
            if not fmt.height:
                continue
            short_edge = min(fmt.width, fmt.height) if fmt.width else fmt.height
            label = f"{short_edge}p"
            
        if label not in grouped:
            grouped[label] = []
        grouped[label].append(fmt)
        
    return grouped

def get_audio_formats(formats: list[dict]) -> list[FormatInfo]:
    """Returns audio-only formats."""
    audio_fmts = []
    for fmt_dict in formats:
        fmt = parse_format(fmt_dict)
        if fmt.is_audio and not fmt.is_video:
            audio_fmts.append(fmt)
    return audio_fmts

def get_available_containers(formats: list[FormatInfo]) -> list[str]:
    """Returns unique container extensions for a list of formats."""
    containers = set()
    for fmt in formats:
        containers.add(fmt.ext)
    return list(containers)
