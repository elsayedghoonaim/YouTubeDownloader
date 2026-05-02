import sys
from typing import Literal
import questionary

def _check_cancel(result):
    if result is None:
        raise KeyboardInterrupt()
    return result

def prompt_url() -> str:
    url = questionary.text("Enter YouTube Video or Playlist URL:", qmark="").ask()
    return _check_cancel(url).strip()

def prompt_download_mode() -> Literal["video", "audio"]:
    choice = questionary.select(
        "What would you like to download?",
        choices=[
            questionary.Choice("Video (with Audio)", "video"),
            questionary.Choice("Audio Only", "audio")
        ],
        qmark=""
    ).ask()
    return _check_cancel(choice)

def prompt_resolution(available_resolutions: list[str]) -> str:
    res = questionary.select(
        "Select desired resolution:",
        choices=available_resolutions,
        qmark=""
    ).ask()
    return _check_cancel(res)

def prompt_container(available_containers: list[str]) -> str:
    if not available_containers:
        return "mp4" # fallback
    if len(available_containers) == 1:
        return available_containers[0]
        
    container = questionary.select(
        "Select desired format:",
        choices=available_containers,
        qmark=""
    ).ask()
    return _check_cancel(container)

def prompt_audio_format() -> tuple[str, str]:
    fmt = questionary.select(
        "Select audio format:",
        choices=['mp3', 'm4a', 'wav', 'flac'],
        default='mp3',
        qmark=""
    ).ask()
    _check_cancel(fmt)
    
    quality = questionary.select(
        "Select audio quality (kbps):",
        choices=['128', '192', '256', '320'],
        default='192',
        qmark=""
    ).ask()
    _check_cancel(quality)
    
    return fmt, quality

def prompt_playlist_confirm(count: int) -> bool:
    choice = questionary.confirm(
        f"Download all {count} videos in playlist?",
        default=True,
        qmark=""
    ).ask()
    return _check_cancel(choice)
