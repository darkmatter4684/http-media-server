# HTTP Media Viewer

A simple, premium-looking web application to browse and view images and videos from a local directory. Built with Python (FastAPI) and Alpine.js.

## Features
- 📂 Directory navigation
- 🖼️ Image Slideshow
- 🎬 Video Player (Auto-advance)
- 📱 Mobile-responsive design
- ✨ Smooth animations and glassmorphism UI

## Prerequisites
- Python 3.11+
- `uv` package manager (recommended) or `pip`

## Installation

1.  Clone or navigate to this directory.
2.  Install dependencies:
    ```bash
    uv sync
    # OR using pip
    pip install fastapi uvicorn aiofiles
    ```

## Usage

Run the server by pointing it to your media directory (e.g., "Drive Z:").

### On Linux / WSL (Ubuntu)
If your Drive Z is mounted at `/mnt/z`:

```bash
uv run main.py --root-dir /mnt/z --port 9088
```

### On Windows
If running natively on Windows:

```bash
uv run main.py --root-dir "Z:\" --port 9088
```

### Accessing the App
Open your browser (or mobile device on the same network) and go to:
[http://localhost:9088](http://localhost:9088)

## Navigation
- Click folders 📁 to navigate deep.
- Click the **Back Arrow** ⬅️ to go up.
- Click **Image Icon** 🖼️ in the header to start an image-only slideshow for the current folder.
- Click **Video Icon** 🎬 in the header to start a video-only playlist for the current folder.
- Click any individual file to start viewing from that file.

## Tech Stack
- **Backend**: Python, FastAPI
- **Frontend**: HTML5, Vanilla CSS, Alpine.js
- **Design**: Custom Glassmorphism Theme
