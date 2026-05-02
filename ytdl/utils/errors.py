class YTDLBaseError(Exception):
    """Base exception for all ytdl errors."""
    pass

class ExtractionError(YTDLBaseError):
    """Raised when yt-dlp fails to extract metadata."""
    pass

class FormatError(YTDLBaseError):
    """Raised when there's an issue with format selection or availability."""
    pass

class DownloadError(YTDLBaseError):
    """Raised when the download or merge process fails."""
    pass

class PlaylistError(YTDLBaseError):
    """Raised when there's an issue processing a playlist."""
    pass
