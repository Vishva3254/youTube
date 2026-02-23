# YouTube Shorts Video Processor

A collection of desktop GUI tools built with Python for processing and formatting videos into YouTube Shorts (1080x1920 vertical format). Each tool handles a different aspect of video preparation and runs as a standalone PyQt5 application.

---

## Tools Overview

| Script | Purpose |
|---|---|
| `shorts_bg_black.py` | Converts any video to vertical format with a solid black background |
| `shorts_bg_blur.py` | Converts any video to vertical format with a blurred version of the video as the background |
| `shorts_add_texts.py` | Overlays timed text captions onto a video |

---

## Requirements

**Python 3.8+**

Install dependencies using pip:

```bash
pip install PyQt5 moviepy opencv-python numpy
```

> Note: `shorts_bg_blur.py` can optionally use CUDA-accelerated GPU processing if OpenCV is built with CUDA support. It falls back to CPU processing automatically if no CUDA device is detected.

---

## How Each Tool Works

### shorts_bg_black.py — Black Background

**What it does:**
Takes any input video and places it centered on a pure black 1080x1920 canvas, then saves the result as a new MP4 file with the original audio preserved.

**Processing flow:**
1. The user selects an input video file via a file dialog.
2. The user selects a destination path for the output file.
3. The script reads every frame of the input video using OpenCV.
4. Each frame is scaled proportionally to fit within the 1080x1920 canvas.
5. The scaled frame is centered on a black background of exactly 1080x1920 pixels.
6. All processed frames are written to a temporary MP4 file.
7. MoviePy merges the original audio track from the input file into the temporary video.
8. The temporary file is deleted and the final output is saved to the chosen path.
9. A progress bar updates in real time as each frame is processed.

---

### shorts_bg_blur.py — Blurred Background

**What it does:**
Same vertical formatting as the black background tool, but instead of a black canvas, the background is a heavily blurred and scaled-up version of the same video frame. This creates a visually cohesive background that matches the content.

**Processing flow:**
1. The user selects an input video file and an output destination.
2. The script checks at startup whether a CUDA-capable GPU is available via OpenCV.
3. For each frame:
   - The frame is scaled up to fill the full 1080x1920 output size.
   - A strong Gaussian blur (51x51 kernel, sigma 30) is applied to this scaled frame to create the background. If a CUDA GPU is available, this blur step runs on the GPU; otherwise it runs on the CPU.
   - The original frame is then scaled proportionally and centered over this blurred background.
4. All composed frames are written to a temporary MP4 file.
5. MoviePy merges the original audio back in.
6. The temporary file is removed and the final output is saved.
7. Processing progress is reported to the UI in real time.

---

### shorts_add_texts.py — Text Overlay

**What it does:**
Adds two configurable timed text captions to an existing video. This is intended for content such as educational shorts where a timeline label and a fact appear at specific moments during playback.

**Configuration (edit at the top of the file before running):**

```python
TIMELINE_TEXT = "Late Cretaceous — 75 to 71 million years ago"
FACT_TEXT     = "Velociraptors were fast, feathered hunters with deadly clawed feet!"

TIMELINE_START = 6.0   # seconds into the video when the timeline text appears
FACT_START     = 7.0   # seconds into the video when the fact text appears
TEXT_DURATION  = 1.0   # how many seconds each text is visible
```

**Processing flow:**
1. The user selects an input video file and an output destination.
2. MoviePy loads the video clip.
3. A `TextClip` is created for `TIMELINE_TEXT` and positioned near the bottom of the frame. It appears at `TIMELINE_START` seconds and remains visible for `TEXT_DURATION` seconds.
4. A second `TextClip` is created for `FACT_TEXT` and positioned slightly higher. It appears at `FACT_START` seconds and remains visible for `TEXT_DURATION` seconds.
5. Both text clips are composited over the original video using `CompositeVideoClip`.
6. The original audio is reattached to the composite.
7. The final video is exported as an H.264/AAC MP4 using the `ultrafast` preset.

---

## Running a Tool

Each script is a standalone application. Run any of them directly:

```bash
python shorts_bg_black.py
python shorts_bg_blur.py
python shorts_add_texts.py
```

A small desktop window will open. Click **Upload Video**, select your source file, then choose where to save the output. The progress bar will track the operation and the UI will confirm when processing is complete.

---

## Output Specifications

| Property | Value |
|---|---|
| Resolution | 1080 x 1920 (9:16 vertical) |
| Video Codec | H.264 (libx264) |
| Audio Codec | AAC |
| Container | MP4 |

---

## Project Structure

```
youTube/
    shorts_add_texts.py    # Text overlay tool
    shorts_bg_black.py     # Black background formatter
    shorts_bg_blur.py      # Blurred background formatter
    README.md
```
