import sys
from pathlib import Path

from ytdl.core.config import DEFAULT_DOWNLOAD_DIR
from ytdl.core.extractor import extract_info, VideoInfo, PlaylistInfo
from ytdl.core.formats import group_video_formats, get_available_containers
from ytdl.core.downloader import download_video, download_audio, download_playlist
from ytdl.utils.sanitize import sanitize_filename, create_output_dir
from ytdl.utils.errors import YTDLBaseError

from ytdl.cli.display import (
    print_banner, print_error, print_success, print_info, 
    print_video_info, print_format_table, progress_hook
)
from ytdl.cli.prompts import (
    prompt_url, prompt_download_mode, prompt_resolution,
    prompt_container, prompt_audio_format, prompt_playlist_confirm
)

def run():
    print_banner()
    
    while True:
        url = prompt_url()
        
        try:
            print_info("Extracting info...")
            info = extract_info(url)
            print_video_info(info)
            
            is_playlist = isinstance(info, PlaylistInfo)
            
            if is_playlist:
                if not prompt_playlist_confirm(len(info.entries)):
                    print_info("Aborted.")
                    continue
            
            mode = prompt_download_mode()
            
            out_dir = DEFAULT_DOWNLOAD_DIR
            if is_playlist:
                safe_title = sanitize_filename(info.title)
                out_dir = out_dir / safe_title
            create_output_dir(out_dir)
            
            if mode == "video":
                # For playlists we just ask format generically as we can't show all formats easily
                if is_playlist:
                    print_info("Playlist detected. Downloading best quality up to 1080p by default.")
                    download_playlist(
                        url=info.url,
                        format_string="bestvideo[height<=1080]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best",
                        output_dir=out_dir,
                        merge_format="mp4",
                        progress_hook=progress_hook
                    )
                else:
                    # Single video
                    grouped_fmts = group_video_formats(info.formats)
                    if not grouped_fmts:
                        print_error("No video formats found!")
                        continue
                        
                    print_format_table(grouped_fmts)
                    
                    def sort_key(k: str) -> int:
                        try: return int(k.replace('p', ''))
                        except: return 0
                    sorted_res = sorted(grouped_fmts.keys(), key=sort_key, reverse=True)
                    
                    target_res = prompt_resolution(sorted_res)
                    target_fmts = grouped_fmts[target_res]
                    
                    containers = get_available_containers(target_fmts)
                    target_container = prompt_container(containers)
                    
                    # Find format ID matching res and container
                    best_fmt = next((f for f in target_fmts if f.ext == target_container), target_fmts[0])
                    
                    print_info(f"Downloading {target_res} as {target_container}...")
                    download_video(
                        url=info.url,
                        format_id=best_fmt.format_id,
                        output_dir=out_dir,
                        merge_format=target_container,
                        progress_hook=progress_hook
                    )
            
            elif mode == "audio":
                codec, quality = prompt_audio_format()
                print_info(f"Downloading Audio as {codec} ({quality}kbps)...")
                
                if is_playlist:
                    postprocessors = [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': codec,
                        'preferredquality': quality,
                    }]
                    download_playlist(
                        url=info.url,
                        format_string="bestaudio/best",
                        output_dir=out_dir,
                        postprocessors=postprocessors,
                        progress_hook=progress_hook
                    )
                else:
                    download_audio(
                        url=info.url,
                        codec=codec,
                        quality=quality,
                        output_dir=out_dir,
                        progress_hook=progress_hook
                    )
            
            print_success(f"Download complete! Saved to {out_dir.absolute()}")
            
        except YTDLBaseError as e:
            print_error(str(e))
        except KeyboardInterrupt:
            print("\n")
            print_info("Operation cancelled by user.")
            break
        except Exception as e:
            print_error(f"An unexpected error occurred: {str(e)}")
            
        choice = input("\nDownload another? (y/n): ").strip().lower()
        if choice not in ('y', 'yes'):
            break

if __name__ == "__main__":
    run()
