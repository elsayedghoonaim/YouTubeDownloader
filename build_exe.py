import os
import subprocess
import sys
import customtkinter

def build():
    # Find the path to customtkinter assets
    ctk_path = os.path.dirname(customtkinter.__file__)
    
    # We build the GUI version of the app
    # `--noconfirm`: Overwrite output directory if it exists
    # `--windowed`: Don't open a console window
    # `--name`: Name of the executable
    # `--add-data`: Include the customtkinter assets
    
    separator = ';' if sys.platform.startswith('win') else ':'
    
    # Path to the default CustomTkinter icon
    icon_path = os.path.join(ctk_path, "assets", "icons", "CustomTkinter_icon_Windows.ico")
    
    command = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name", "YouTubeDownloader",
        "--icon", icon_path,
        "--add-data", f"{ctk_path}{separator}customtkinter/",
        "ytdl/gui/app.py"
    ]
    
    print("Running PyInstaller with command:")
    print(" ".join(command))
    
    subprocess.run(command, check=True)
    
    print("\nBuild complete! You can find the executable in the 'dist/YouTubeDownloader' folder.")

if __name__ == "__main__":
    build()
