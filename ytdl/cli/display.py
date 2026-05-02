import shutil
import sys
from typing import Any

from ytdl.core.formats import FormatInfo
from ytdl.core.extractor import VideoInfo, PlaylistInfo
from ytdl.utils.sanitize import format_filesize

import arabic_reshaper
from bidi.algorithm import get_display

# ANSI colors
C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_BLUE = "\033[94m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_CYAN = "\033[96m"

def fix_arabic(text: str) -> str:
    if not text:
        return text
    reshaped_text = arabic_reshaper.reshape(text)
    return get_display(reshaped_text)

def print_banner():
    """Prints application banner."""
    print(f"\n{C_BOLD}{C_BLUE}======================================={C_RESET}")
    print(f"{C_BOLD}{C_CYAN}    YouTube Downloader (yt-dlp)    {C_RESET}")
    print(f"{C_BOLD}{C_BLUE}======================================={C_RESET}\n")

def print_error(msg: str):
    print(f"{C_RED}[X] Error: {msg}{C_RESET}")

def print_success(msg: str):
    print(f"{C_GREEN}[+] {msg}{C_RESET}")

def print_info(msg: str):
    print(f"{C_BLUE}[*] {msg}{C_RESET}")

def print_video_info(info: VideoInfo | PlaylistInfo):
    print(f"\n{C_BOLD}Title:{C_RESET} {fix_arabic(info.title)}")
    print(f"{C_BOLD}Channel:{C_RESET} {fix_arabic(info.uploader)}")
    if isinstance(info, VideoInfo) and info.duration:
        m, s = divmod(info.duration, 60)
        print(f"{C_BOLD}Duration:{C_RESET} {m}m {s}s")
    if isinstance(info, PlaylistInfo):
        print(f"{C_BOLD}Videos in Playlist:{C_RESET} {len(info.entries)}")
    print()

def print_format_table(grouped_formats: dict[str, list[FormatInfo]]):
    """Prints available resolutions in a structured table."""
    print(f"{C_BOLD}{C_YELLOW}Available Video Resolutions:{C_RESET}\n")
    
    # Sort resolutions (e.g. 1080p, 720p, 480p) descending
    def sort_key(k: str) -> int:
        try:
            return int(k.replace('p', ''))
        except:
            return 0
            
    sorted_res = sorted(grouped_formats.keys(), key=sort_key, reverse=True)
    
    for res in sorted_res:
        formats = grouped_formats[res]
        size_str = "Unknown"
        # Try to find a format with a filesize to show
        for f in formats:
            if f.filesize:
                size_str = format_filesize(f.filesize)
                break
                
        print(f"  {C_CYAN}- {res}{C_RESET} (approx. {size_str})")
        # List containers for this res
        containers = set(f.ext for f in formats)
        print(f"    Available as: {', '.join(containers)}")
    print()

def progress_hook(d: dict[str, Any]):
    """Hook for yt-dlp to show progress."""
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', 'N/A').strip()
        speed = d.get('_speed_str', 'N/A').strip()
        eta = d.get('_eta_str', 'N/A').strip()
        
        # Simple carriage return update
        sys.stdout.write(f"\r{C_YELLOW}Downloading...{C_RESET} {percent} | Speed: {speed} | ETA: {eta}   ")
        sys.stdout.flush()
    elif d['status'] == 'finished':
        print(f"\r{C_GREEN}Download finished! Processing...{C_RESET}                    ")
