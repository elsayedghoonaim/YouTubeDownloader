import re
from pathlib import Path

def sanitize_filename(name: str) -> str:
    """
    Sanitize a string to be a safe filename across OSes.
    """
    if not name:
        return "Unknown_Title"
    # Replace invalid chars with underscore
    name = re.sub(r'[\\/*?:"<>|]', '_', name)
    # Remove leading/trailing spaces and dots
    return name.strip(' .')

def create_output_dir(path: Path) -> Path:
    """
    Ensure the output directory exists and return it.
    """
    path.mkdir(parents=True, exist_ok=True)
    return path

def format_filesize(bytes_val: int | None) -> str:
    """
    Convert bytes to a human-readable format.
    """
    if not bytes_val:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f} PB"
