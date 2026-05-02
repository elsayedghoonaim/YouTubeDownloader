# YouTube Video & Playlist Downloader

A production-ready YouTube video and playlist downloader with a modern, dark-mode graphical interface. Built using `yt-dlp` as the core extraction engine and `imageio-ffmpeg` for seamless media merging — no system-level installs required.

---

## Getting the App

### Option 1: Download the Executable (Recommended)

No Python or any other software required. Just download and run.

1. Go to the [Releases](https://github.com/elsayedghoonaim/YouTubeDownloader/releases) page.
2. Download `YouTubeDownloader.exe` from the latest release.
3. Double-click to launch. That's it.

> Downloaded videos are saved automatically to your system's **Downloads** folder.

### Option 2: Run from Source

Requires Python 3.10+.

```bash
# 1. Clone the repository
git clone https://github.com/elsayedghoonaim/YouTubeDownloader.git
cd YouTubeDownloader

# 2. Install dependencies
pip install -e .

# 3. Launch the GUI
python -m ytdl.gui.app

# Or use the legacy CLI version
python -m ytdl
```

---

## How to Use

1. **Paste a URL** — Enter any YouTube video or playlist link and click **Fetch**.
2. **Preview** — The app loads the video thumbnail, title, and channel name instantly.
3. **Choose your options** — Use the dropdowns to select:
   - Mode: `Video` or `Audio`
   - Resolution: from 144p up to 4K/2160p
   - Format: `mp4`, `webm` for video — `mp3`, `m4a`, `wav`, `flac` for audio
4. **Download** — Click the green **Download** button and watch the real-time progress bar.

---

## Key Features

- **Modern GUI** — Sleek dark-mode interface built with CustomTkinter.
- **Video Thumbnail Preview** — Displays the video or playlist thumbnail on fetch.
- **Full Resolution Support** — Every available quality from 144p to 4K is listed.
- **Native Player Compatibility** — Intelligently selects AAC audio when merging into MP4, ensuring compatibility with Windows Media Player, iPhones, and smart TVs.
- **Audio Extraction** — Download audio-only in MP3, M4A, WAV, or FLAC.
- **Playlist Support** — Downloads all playlist videos into a named sub-folder.
- **Zero Setup FFmpeg** — Uses `imageio-ffmpeg` to bundle FFmpeg. No system install needed.
- **Arabic Title Support** — Correctly renders right-to-left Arabic titles and channel names.
- **Portable** — The `.exe` bundles everything. Works on any Windows machine with no dependencies.

---

## Building the Executable Yourself

If you have cloned the repository and want to compile your own `.exe`:

```bash
pip install -e .
python build_exe.py
```

The output will be a single `YouTubeDownloader.exe` file inside the `dist/` folder.

---

## Project Structure

```text
YouTubeDownloader/
├── build_exe.py         # PyInstaller build script — compiles the .exe
├── pyproject.toml       # Project metadata and dependencies
├── README.md
└── ytdl/
    ├── gui/             # Graphical User Interface (CustomTkinter)
    │   ├── app.py       # Main window, layout, threading, download orchestration
    │   └── preview.py   # Thumbnail fetching and rendering
    ├── cli/             # Legacy Command-Line Interface
    │   ├── app.py       # CLI orchestrator loop
    │   ├── display.py   # Terminal output formatting and Arabic text rendering
    │   └── prompts.py   # Interactive arrow-key menus (questionary)
    ├── core/            # Core engine (shared between GUI and CLI)
    │   ├── config.py    # FFmpeg path resolution and global settings
    │   ├── downloader.py # yt-dlp execution and stream merging logic
    │   ├── extractor.py # Metadata and thumbnail fetching
    │   └── formats.py   # Stream parsing and resolution grouping
    └── utils/
        ├── errors.py    # Custom exception hierarchy
        └── sanitize.py  # Safe filename and path generation
```

---

## Disclaimer

This tool is intended for personal use and educational purposes only. Please respect YouTube's Terms of Service and applicable copyright laws when downloading content.
