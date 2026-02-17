import os
import argparse
from pathlib import Path
from typing import List, Optional
import mimetypes

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()

# Global configuration for media root
MEDIA_ROOT: Path = Path(".")

IGNORED_FILES = {
    "thumbs.db", "desktop.ini", ".ds_store", 
    "ehthumbs.db", "thumbs.db:encryptable"
}

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".tiff", ".svg"
}

VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".3gp"
}

class FileEntry(BaseModel):
    name: str
    path: str
    is_dir: bool
    type: Optional[str] = None # 'image', 'video', or None

def get_media_type(filename: str) -> Optional[str]:
    # 1. Try common extensions map (faster and consistent)
    ext = os.path.splitext(filename)[1].lower()
    if ext in IMAGE_EXTENSIONS:
        return "image"
    if ext in VIDEO_EXTENSIONS:
        return "video"

    # 2. Fallback to mimetypes
    mime_type, _ = mimetypes.guess_type(filename)
    if not mime_type:
        return None
    if mime_type.startswith("image/"):
        return "image"
    if mime_type.startswith("video/"):
        return "video"
    return None

@app.get("/api/list", response_model=List[FileEntry])
async def list_directory(path: str = Query("", description="Relative path from media root")):
    """List contents of a directory."""
    try:
        # Prevent directory traversal attacks
        safe_path = os.path.normpath(path).lstrip(os.sep)
        target_dir = (MEDIA_ROOT / safe_path).resolve()
        
        if not str(target_dir).startswith(str(MEDIA_ROOT.resolve())):
             raise HTTPException(status_code=403, detail="Access denied")
        
        if not target_dir.exists() or not target_dir.is_dir():
             raise HTTPException(status_code=404, detail="Directory not found")

        entries = []
        
        with os.scandir(target_dir) as it:
            # Sort: Directories first (by name), then Files (by name)
            # We fetch all first to sort
            all_entries = sorted(list(it), key=lambda e: (not e.is_dir(), e.name.lower()))
            
            seen_names = set()

            for entry in all_entries:
                name_lower = entry.name.lower()
                
                # Filters
                if entry.name.startswith("."):
                    continue
                if name_lower in IGNORED_FILES:
                    continue
                if entry.name.startswith("._"): # Mac/Linux metadata AppleDouble
                    continue
                if "Zone.Identifier" in entry.name: # Windows ADS files
                    continue
                
                # STRICT Deduplication by lower-case name 
                # This catches case-sensitivity duplicates if files are visually same or sidecars
                if name_lower in seen_names:
                    continue
                seen_names.add(name_lower) # Store lower case version

                entry_type = None
                if entry.is_file():
                    entry_type = get_media_type(entry.name)

                rel_path = str(Path(safe_path) / entry.name)
                # Keep paths simple for frontend: force forward slashes
                rel_path = rel_path.replace("\\", "/") 

                entries.append(FileEntry(
                    name=entry.name,
                    path=rel_path,
                    is_dir=entry.is_dir(),
                    type=entry_type
                ))
        return entries

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/media/{file_path:path}")
async def get_media(file_path: str):
    """Serve media files securely."""
    # Prevent directory traversal
    safe_path = os.path.normpath(file_path).lstrip(os.sep)
    file_full_path = (MEDIA_ROOT / safe_path).resolve()

    if not str(file_full_path).startswith(str(MEDIA_ROOT.resolve())):
        raise HTTPException(status_code=403, detail="Access denied")
    
    if not file_full_path.exists() or not file_full_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(file_full_path)

# Serve static files for the frontend
app.mount("/", StaticFiles(directory="static", html=True), name="static")

def main():
    parser = argparse.ArgumentParser(description="Serve a directory of media files.")
    parser.add_argument("--root-dir", type=str, required=True, help="Root directory to serve media from")
    parser.add_argument("--port", type=int, default=9088, help="Port to run the server on")
    args = parser.parse_args()

    global MEDIA_ROOT
    MEDIA_ROOT = Path(args.root_dir).resolve()
    
    if not MEDIA_ROOT.exists():
        print(f"Error: Directory '{MEDIA_ROOT}' does not exist.")
        return

    print(f"Serving media from: {MEDIA_ROOT}")
    print(f"Server starting on http://0.0.0.0:{args.port}")
    
    uvicorn.run(app, host="0.0.0.0", port=args.port)

if __name__ == "__main__":
    main()
