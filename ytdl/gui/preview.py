import io
import urllib.request
from typing import Optional
from PIL import Image
import customtkinter as ctk

def load_image_from_url(url: str, size: tuple[int, int] = (320, 180)) -> Optional[ctk.CTkImage]:
    """
    Downloads an image from a URL and converts it into a CTkImage for CustomTkinter.
    Performs a synchronous network request, so it should be called from a background thread.
    """
    if not url:
        return None
        
    try:
        # User-Agent is sometimes required by YouTube to fetch thumbnails successfully
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            raw_data = response.read()
            
        pil_image = Image.open(io.BytesIO(raw_data))
        
        # Crop or resize here if needed, but CTkImage handles scaling gracefully
        return ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=size)
    except Exception as e:
        print(f"Failed to load thumbnail: {e}")
        return None
