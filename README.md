# 🎥 YouTube Video & Playlist Downloader

A production-ready, highly interactive Command Line Interface (CLI) application for downloading YouTube videos and playlists. 

Built using `yt-dlp` as the core extraction engine and `imageio-ffmpeg` for seamless media merging, this tool offers a robust, zero-configuration downloading experience. It features full 4K resolution support, direct audio extraction, and dynamic format selection.

---

## ✨ Key Features

- **Interactive UI**: A sleek, arrow-key navigable menu powered by `questionary`. No more typing out resolutions or formats manually.
- **Zero FFmpeg Setup**: Utilizes the `imageio-ffmpeg` Python package to bundle a local FFmpeg executable. You do **not** need to install FFmpeg on your system to merge high-quality video and audio streams.
- **Maximum Quality Selection**: Automatically fetches every available resolution straight from YouTube (from 144p up to 4K/2160p) and presents them cleanly.
- **Native Player Compatibility**: Intelligently grabs AAC (`m4a`) audio streams when downloading into an `mp4` container. This ensures 100% compatibility with legacy media players like **Windows Media Player**, iPhones, and smart TVs without requiring Opus-to-AAC re-encoding.
- **Audio-Only Mode**: Need just the music or podcast? Extract the audio directly into `mp3`, `m4a`, `wav`, or `flac` at your preferred bitrate (up to 320kbps).
- **Playlist Handling**: Paste a playlist URL to automatically detect, organize, and download all videos sequentially into a cleanly named sub-folder.
- **Right-to-Left Language Support**: Built-in `arabic-reshaper` and `python-bidi` integration ensures that Arabic video titles and channel names render perfectly in the terminal without disjointed or reversed characters.

---

## 🚀 Installation

Ensure you have Python 3.10 or newer installed on your system. 

1. Clone or download this repository.
2. Navigate to the project directory in your terminal.
3. Install the package and its dependencies using pip:

```bash
pip install -e .
```

### Dependencies
- `yt-dlp`: Core extraction and download engine.
- `imageio-ffmpeg`: Provides the localized FFmpeg binary for muxing.
- `questionary`: Powers the interactive terminal menus.
- `arabic-reshaper` & `python-bidi`: Fixes RTL text rendering in standard terminals.

---

## 🎮 Usage

You can launch the downloader from anywhere in your terminal once installed:

```bash
python -m ytdl
# or simply
ytdl
```

### The Download Flow

1. **URL Prompt**: Paste your YouTube Video or Playlist link.
2. **Mode Selection**: Use your arrow keys to choose between `Video (with Audio)` or `Audio Only`.
3. **Format Selection**: 
   - Choose your desired resolution (e.g., `1080p`, `2160p`).
   - Select your preferred container format (e.g., `mp4`, `webm`).
4. **Download**: A real-time progress bar will appear.
5. **Output**: By default, files are saved to a `./downloads` folder in the directory where you ran the command.

---

## 🏗️ Architecture

The codebase follows a strict, modular separation of concerns:

```text
ytdl/
├── cli/
│   ├── app.py           # Main orchestrator loop
│   ├── display.py       # Terminal formatting, progress bars, RTL text handling
│   └── prompts.py       # Interactive questionary menus
├── core/
│   ├── config.py        # Centralized settings & FFmpeg binary resolution
│   ├── downloader.py    # yt-dlp execution and format configuration logic
│   ├── extractor.py     # Metadata fetching (differentiates videos vs playlists)
│   └── formats.py       # Parses and filters raw yt-dlp stream dictionaries
└── utils/
    ├── errors.py        # Custom exception hierarchy
    └── sanitize.py      # OS-safe filename and path generation
```

This modularity ensures the core downloading logic (`core/`) remains entirely independent of the user interface (`cli/`), making it easy to swap the CLI for a GUI or REST API in the future.

---

## ⚠️ Disclaimer

This tool is designed for educational purposes and personal archiving of public content. Please respect copyright laws and YouTube's Terms of Service when downloading media.
