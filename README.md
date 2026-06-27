# 🎬 Video Editor Studio

A lightweight browser-based video editing application built with
**Python + Streamlit + MoviePy**.

Video Editor Studio allows users to upload videos and perform common
editing operations directly from a simple web interface --- without
requiring professional editing software.

🌐 **Developer Portfolio:**\
https://sudipdebnath-cloud.github.io/

------------------------------------------------------------------------

## ✨ Features

## ✂️ Video Trimming

-   Select custom start and end points
-   Preview selected video range
-   Cut unwanted sections easily

## 📐 Smart Aspect Ratio Conversion

Automatically resize videos for different platforms:

-   Original format
-   📱 9:16 Vertical (Reels / Shorts / TikTok)
-   ⬛ 1:1 Square format

Uses smart center cropping to maintain the important area.

------------------------------------------------------------------------

## ⚡ Speed Control

Adjust playback speed:

-   0.25x
-   0.5x
-   1x (Normal)
-   2x
-   3x

------------------------------------------------------------------------

## ⏪ Reverse Video

Reverse video playback with optional audio handling.

Options: - Reverse video sequence - Keep original audio playing forward

------------------------------------------------------------------------

## 🎵 Audio Editing

Add custom background music.

Supported formats:

-   MP3
-   WAV

Features: - Background volume control - Mix with original audio -
Replace original audio

------------------------------------------------------------------------

## 🎥 Extract Audio From Video

Upload another video and extract its audio track.

Features:

-   Select audio range
-   Preview extracted audio
-   Add extracted audio to main video

------------------------------------------------------------------------

## 🏷️ Watermark / Logo Overlay

Add branding to videos.

Supported images:

-   PNG
-   JPG
-   JPEG

Customization:

-   Top Left
-   Top Right
-   Bottom Left
-   Bottom Right
-   Center

Options:

-   Resize watermark
-   Adjust transparency

------------------------------------------------------------------------

# 🛠️ Tech Stack

### Backend

-   Python

### Video Processing

-   MoviePy

### Frontend UI

-   Streamlit

### Image Processing

-   Pillow

------------------------------------------------------------------------

# 📂 Project Structure

``` text
VideoEditor/
│
├── app.py
├── requirements.txt
└── README.md
```

------------------------------------------------------------------------

# 🚀 Installation

Clone repository:

``` bash
git clone https://github.com/YOUR_USERNAME/video-editor-studio.git
```

Enter project folder:

``` bash
cd video-editor-studio
```

Create virtual environment:

``` bash
python -m venv venv
```

Activate environment:

### macOS / Linux

``` bash
source venv/bin/activate
```

### Windows

``` bash
venv\Scripts\activate
```

Install dependencies:

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

# ▶️ Run Application

Start Streamlit:

``` bash
streamlit run app.py
```

Open:

``` text
http://localhost:8501
```

------------------------------------------------------------------------

# ⚙️ How It Works

1.  Upload a video
2.  Select editing options
3.  Apply:
    -   trimming
    -   crop
    -   speed changes
    -   reverse
    -   audio editing
    -   watermark
4.  Render final video
5.  Download processed file

------------------------------------------------------------------------

# 🔮 Future Improvements

-   Timeline editor
-   Video filters
-   Transitions
-   Text captions
-   AI subtitle generation
-   Voice-over support
-   Cloud rendering
-   Mobile optimized UI

------------------------------------------------------------------------

# 👨‍💻 Author

**Sudip Debnath**

Full Stack Developer

Portfolio: https://sudipdebnath-cloud.github.io/

------------------------------------------------------------------------

⭐ If you like this project, consider giving it a star!
