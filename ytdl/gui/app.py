import threading
from typing import Any
import customtkinter as ctk

from ytdl.core.config import DEFAULT_DOWNLOAD_DIR
from ytdl.core.extractor import extract_info, VideoInfo, PlaylistInfo
from ytdl.core.formats import group_video_formats, get_available_containers
from ytdl.core.downloader import download_video, download_audio, download_playlist
from ytdl.utils.sanitize import sanitize_filename, create_output_dir
from ytdl.utils.errors import YTDLBaseError

from ytdl.gui.preview import load_image_from_url
import arabic_reshaper
from bidi.algorithm import get_display

def fix_arabic(text: str) -> str:
    if not text: return text
    return get_display(arabic_reshaper.reshape(text))

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class YouTubeDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("YouTube Downloader")
        self.geometry("600x750")
        self.resizable(False, False)
        
        # State
        self.current_info = None
        self.grouped_formats = {}
        
        self._build_ui()
        
    def _build_ui(self):
        # Header
        self.header_label = ctk.CTkLabel(self, text="YouTube Downloader", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.pack(pady=(20, 10))
        
        # URL Frame
        self.url_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.url_frame.pack(pady=10, padx=20, fill="x")
        
        self.url_entry = ctk.CTkEntry(self.url_frame, placeholder_text="Enter YouTube Video or Playlist URL...", height=40)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.fetch_btn = ctk.CTkButton(self.url_frame, text="Fetch", width=100, height=40, command=self.on_fetch_clicked)
        self.fetch_btn.pack(side="right")
        
        # Status Label
        self.status_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.status_label.pack(pady=5)
        
        # Preview Frame (Hidden initially)
        self.preview_frame = ctk.CTkFrame(self)
        
        self.thumbnail_label = ctk.CTkLabel(self.preview_frame, text="No Preview Available", width=320, height=180, fg_color="black")
        self.thumbnail_label.pack(pady=10)
        
        self.title_label = ctk.CTkLabel(self.preview_frame, text="", font=ctk.CTkFont(size=16, weight="bold"), wraplength=500)
        self.title_label.pack(pady=(0, 5), padx=10)
        
        self.channel_label = ctk.CTkLabel(self.preview_frame, text="", text_color="gray")
        self.channel_label.pack(pady=(0, 10))
        
        # Options Frame
        self.options_frame = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        self.options_frame.pack(pady=10, fill="x", padx=20)
        
        # Mode Menu
        self.mode_var = ctk.StringVar(value="Video")
        self.mode_menu = ctk.CTkOptionMenu(self.options_frame, values=["Video", "Audio"], variable=self.mode_var, command=self.on_mode_changed)
        self.mode_menu.grid(row=0, column=0, padx=10, pady=10)
        
        # Resolution Menu
        self.res_var = ctk.StringVar(value="Resolution")
        self.res_menu = ctk.CTkOptionMenu(self.options_frame, values=[], variable=self.res_var, command=self.on_res_changed)
        self.res_menu.grid(row=0, column=1, padx=10, pady=10)
        
        # Format Menu
        self.format_var = ctk.StringVar(value="Format")
        self.format_menu = ctk.CTkOptionMenu(self.options_frame, values=["mp4", "webm"], variable=self.format_var)
        self.format_menu.grid(row=0, column=2, padx=10, pady=10)
        
        # Download Button
        self.download_btn = ctk.CTkButton(self.preview_frame, text="Download", height=40, fg_color="#2ecc71", hover_color="#27ae60", command=self.on_download_clicked)
        self.download_btn.pack(pady=20, fill="x", padx=40)
        
        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(self.preview_frame)
        self.progress_bar.set(0)
        
        self.progress_text = ctk.CTkLabel(self.preview_frame, text="")
        
    def set_status(self, text: str, color="gray"):
        self.status_label.configure(text=text, text_color=color)

    def on_fetch_clicked(self):
        url = self.url_entry.get().strip()
        if not url:
            self.set_status("Please enter a valid URL.", "red")
            return
            
        self.set_status("Fetching metadata...", "cyan")
        self.fetch_btn.configure(state="disabled")
        self.preview_frame.pack_forget()
        self.progress_bar.pack_forget()
        self.progress_text.pack_forget()
        
        # Run in thread
        threading.Thread(target=self._fetch_metadata_worker, args=(url,), daemon=True).start()

    def _fetch_metadata_worker(self, url: str):
        try:
            info = extract_info(url)
            self.current_info = info
            
            # Fetch thumbnail
            thumb_img = load_image_from_url(info.thumbnail)
            
            self.after(0, self._on_metadata_success, info, thumb_img)
        except YTDLBaseError as e:
            self.after(0, self.set_status, str(e), "red")
            self.after(0, lambda: self.fetch_btn.configure(state="normal"))
        except Exception as e:
            self.after(0, self.set_status, f"Unexpected error: {str(e)}", "red")
            self.after(0, lambda: self.fetch_btn.configure(state="normal"))

    def _on_metadata_success(self, info: VideoInfo | PlaylistInfo, thumb_img: ctk.CTkImage | None):
        self.set_status("Ready to download.", "green")
        self.fetch_btn.configure(state="normal")
        
        # Update UI
        if thumb_img:
            self.thumbnail_label.configure(image=thumb_img, text="")
        else:
            self.thumbnail_label.configure(image="", text="No Preview Available")
            
        self.title_label.configure(text=fix_arabic(info.title))
        
        if isinstance(info, PlaylistInfo):
            self.channel_label.configure(text=f"{fix_arabic(info.uploader)} • {len(info.entries)} Videos")
        else:
            self.channel_label.configure(text=fix_arabic(info.uploader))
            
        # Parse formats if single video
        if isinstance(info, VideoInfo):
            self.grouped_formats = group_video_formats(info.formats)
            
            def sort_key(k: str) -> int:
                try: return int(k.replace('p', ''))
                except: return 0
                
            sorted_res = sorted(self.grouped_formats.keys(), key=sort_key, reverse=True)
            self.res_menu.configure(values=sorted_res)
            if sorted_res:
                self.res_menu.set(sorted_res[0])
                self.on_res_changed(sorted_res[0])
        else:
            # Playlist
            self.res_menu.configure(values=["Best Available"])
            self.res_menu.set("Best Available")
            self.format_menu.configure(values=["mp4", "webm", "mp3", "m4a"])
            self.format_menu.set("mp4")
            
        self.on_mode_changed(self.mode_var.get())
        self.preview_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def on_mode_changed(self, mode: str):
        if mode == "Video":
            self.res_menu.configure(state="normal")
            if isinstance(self.current_info, VideoInfo) and self.res_var.get() in self.grouped_formats:
                self.on_res_changed(self.res_var.get())
            elif isinstance(self.current_info, PlaylistInfo):
                self.format_menu.configure(values=["mp4", "webm"])
                self.format_menu.set("mp4")
        else:
            # Audio mode
            self.res_menu.configure(state="disabled")
            self.format_menu.configure(values=["mp3", "m4a", "wav", "flac"])
            self.format_menu.set("mp3")

    def on_res_changed(self, res: str):
        # We use FFmpeg to merge streams, so we can always remux into mp4 or webm
        # regardless of what the native stream container (ext) is.
        if self.mode_var.get() == "Video":
            self.format_menu.configure(values=["mp4", "webm"])
            # Keep current selection if valid, else default to mp4
            if self.format_var.get() not in ["mp4", "webm"]:
                self.format_menu.set("mp4")

    def on_download_clicked(self):
        self.download_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_text.configure(text="Starting download...")
        self.progress_bar.pack(pady=(0, 5), fill="x", padx=40)
        self.progress_text.pack(pady=(0, 20))
        
        mode = self.mode_var.get()
        target_res = self.res_var.get()
        target_format = self.format_var.get()
        
        threading.Thread(target=self._download_worker, args=(mode, target_res, target_format), daemon=True).start()

    def _progress_hook(self, d: dict[str, Any]):
        if d['status'] == 'downloading':
            import re
            def clean_ansi(text: str) -> str:
                # Strips all ANSI escape sequences (colors, formatting)
                ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
                return ansi_escape.sub('', text)

            percent_str = clean_ansi(d.get('_percent_str', '0%')).strip().replace('%', '')
            try:
                percent = float(percent_str) / 100.0
                speed = clean_ansi(d.get('_speed_str', 'N/A')).strip()
                eta = clean_ansi(d.get('_eta_str', 'N/A')).strip()
                
                self.after(0, self.progress_bar.set, percent)
                self.after(0, lambda: self.progress_text.configure(text=f"Downloading... {percent*100:.1f}% | Speed: {speed} | ETA: {eta}"))
            except:
                pass
        elif d['status'] == 'finished':
            self.after(0, self.progress_bar.set, 1.0)
            self.after(0, lambda: self.progress_text.configure(text="Processing/Merging streams..."))

    def _download_worker(self, mode: str, res: str, fmt: str):
        try:
            info = self.current_info
            is_playlist = isinstance(info, PlaylistInfo)
            
            out_dir = DEFAULT_DOWNLOAD_DIR
            if is_playlist:
                out_dir = out_dir / sanitize_filename(info.title)
            create_output_dir(out_dir)
            
            if mode == "Video":
                if is_playlist:
                    download_playlist(
                        url=info.url,
                        format_string="bestvideo[height<=1080]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best",
                        output_dir=out_dir,
                        merge_format=fmt,
                        progress_hook=self._progress_hook
                    )
                else:
                    target_fmts = self.grouped_formats.get(res, [])
                    best_fmt = next((f for f in target_fmts if f.ext == fmt), None)
                    if not best_fmt and target_fmts:
                        best_fmt = target_fmts[0]
                        
                    if best_fmt:
                        download_video(
                            url=info.url,
                            format_id=best_fmt.format_id,
                            output_dir=out_dir,
                            merge_format=fmt,
                            progress_hook=self._progress_hook
                        )
                    else:
                        raise YTDLBaseError("Selected format not found.")
            else:
                # Audio Mode
                if is_playlist:
                    postprocessors = [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': fmt,
                        'preferredquality': '192',
                    }]
                    download_playlist(
                        url=info.url,
                        format_string="bestaudio/best",
                        output_dir=out_dir,
                        postprocessors=postprocessors,
                        progress_hook=self._progress_hook
                    )
                else:
                    download_audio(
                        url=info.url,
                        codec=fmt,
                        quality='192',
                        output_dir=out_dir,
                        progress_hook=self._progress_hook
                    )
                    
            self.after(0, lambda: self.progress_text.configure(text=f"Download complete! Saved to {out_dir.absolute()}"))
            self.after(0, self.set_status, "Success!", "green")
        except Exception as e:
            self.after(0, lambda: self.progress_text.configure(text=f"Error: {str(e)}"))
            self.after(0, self.set_status, "Download failed.", "red")
        finally:
            self.after(0, lambda: self.download_btn.configure(state="normal"))

def run():
    app = YouTubeDownloaderApp()
    app.mainloop()

if __name__ == "__main__":
    run()
