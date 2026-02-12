# 🎵 YouTube Audio Processing Pipeline

A complete Python pipeline for downloading, splitting, cleaning, and transcribing Bengali audio from YouTube videos.


## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Project Starts](#project-starts)
- [Output Format](#output-format)
- [Opening Output in Excel](#opening-output-in-excel)
- [Configuration](#configuration)
---

## 🎯 Overview

This pipeline processes YouTube videos to create a structured dataset of audio segments with transcriptions. It's specifically optimized for **Bengali language** content but works with any language.

**Pipeline Flow:**
```
YouTube URL → Download Audio → Split on Silence → Clean Audio → Transcribe → Save Dataset
```

**Output:**
- Clean audio segments (2-15 seconds each)
- Pipe-delimited CSV with transcriptions
- LJSpeech-style format ready for TTS/ASR training

---

## ✨ Features

### Core Features
- ✅ **YouTube Audio Download**: Extracts audio in WAV format (22050 Hz, mono, 16-bit PCM)
- ✅ **Intelligent Splitting**: Silence-based segmentation with smart merging/splitting
- ✅ **Audio Cleaning**: Noise reduction while preserving natural speech quality
- ✅ **High-Accuracy Transcription**: Uses OpenAI Whisper large-v3 model (best available)
- ✅ **Manual Transcription**: Interactive fallback for failed segments
- ✅ **Resume Support**: Skip already-downloaded videos
- ✅ **Multiple Videos**: Process multiple videos in one run

### Advanced Features
- Automatic loudness normalization
- Silence trimming from segment edges
- UTF-8 encoded output for Bengali text
- Progress tracking and detailed logging
- Error handling and graceful failures

---

## 📦 Requirements

### System Requirements
- **Python**: 3.8 or higher
- **FFmpeg**: Required for audio processing
- **Disk Space**: At least 10 GB free (for Whisper model and audio files)
- **RAM**: 4 GB minimum, 8 GB recommended
- **Internet**: Required for downloading videos and Whisper model

### Python Dependencies
See `requirements.txt` for complete list. 

## 🚀 Installation

### Step 1: Install Python

**Check if Python is installed:**
```bash
python --version
```

**If not installed:**
- Download from [python.org](https://python.org/downloads/)

### Step 2: Install FFmpeg

FFmpeg is required for audio/video processing.

#### Windows
```bash
# Using Chocolatey (recommended)
choco install ffmpeg

# OR download manually from: https://ffmpeg.org/download.html
# Add to PATH manually
```

#### macOS
```bash
# Using Homebrew
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Verify installation:**
```bash
ffmpeg -version
```

### Step 3: Download Project Files

Download all project files:
```
pipeline.py
manual_transcribe.py
config.py
requirements.txt
README.md
```

Place them in a project folder (`YouTube_Audio_Project`)

### Step 4: Set Up Virtual Environment

Open terminal in your project folder and run:

**Windows:**
```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate


**macOS/Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate


### Step 5: Install Python Packages

```bash
# Upgrade pip first
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```


## ⚡ Project Starts

### 1. Configure Your Video

Edit `config.py` to set your YouTube URL:

```python
VIDEOS = [
    {
        'url': 'https://youtu.be/YOUR_VIDEO_ID',
        'speaker': 'speaker1'
    },
]
```

### 2. Run the Pipeline

```bash
python pipeline.py
```

### 3. Check Output

Your results will be in the `output/` folder:
```
output/
├── wavs/           # Audio segments
│   ├── audio_000000.wav
│   ├── audio_000001.wav
│   └── ...
└── metadata.csv    # Transcriptions
```

### 4. Manual Transcription (if needed)

If Whisper fails or you want to add/correct transcriptions:

**Run:**
```bash
python manual_transcribe.py
```

**Commands:**
- Type the transcription and press Enter to save
- Type `SKIP` to skip current segment
- Type `QUIT` to exit and save progress

---

## 📊 Output Format

### Directory Structure

```
output/
├── wavs/                    # All audio segments
│   ├── audio_000000.wav    # First segment
│   ├── audio_000001.wav    # Second segment
│   └── ...
├── metadata.csv             # Transcriptions (pipe-delimited)
├── raw_audio/              # Original downloads
│   └── speaker1_raw.wav
└── downloaded_videos.json  # Resume tracking
```

### metadata.csv Format

**Format:** Pipe-delimited (LJSpeech-style)
```
filename|transcription|speaker_name
```
---

## 📈 Opening Output in Excel

### ⚠️ Important: Excel Encoding Issue

**Problem:** Excel shows Bengali text as garbage (boxes/weird characters)

**Why?** Excel opens CSV files using wrong encoding (Windows-1252 instead of UTF-8)

**Solution:** Import the file correctly using one of these methods:

---

### Method 1: Import as UTF-8 (Recommended)

**Excel 2016 and newer:**

1. **Open Excel** (blank workbook)

2. **Go to Data tab** → Click **"Get Data"** → **"From File"** → **"From Text/CSV"**

3. **Select your file**: Browse to `output/metadata.csv`

4. **Configure Import Settings:**
   - **File Origin**: Change to **"65001: Unicode (UTF-8)"**
   - **Delimiter**: Change to **"Pipe (|)"** or **"Custom"** and enter `|`
   
5. **Preview**: You should now see Bengali text correctly!

6. **Click "Load"**: Data imports into Excel with proper formatting

**Excel 2013 and older:**

1. **Go to Data** → **"From Text"**

2. **Select file** → Click **"Import"**

3. **Text Import Wizard:**
   - Step 1: Choose **"Delimited"** → **File origin**: **"65001: Unicode (UTF-8)"** → Next
   - Step 2: Delimiter: Check **"Other"** and type `|` → Next
   - Step 3: Column data format: **"General"** → Finish

4. **Choose where to place data** → OK

---

### Method 2: Use Google Sheets (Easiest!)

**Automatic UTF-8 Detection:**

1. Go to [Google Sheets](https://sheets.google.com)

2. **File** → **Import** → **Upload** → Select `metadata.csv`

3. **Import Settings:**
   - Separator type: **Custom** → Enter `|`
   - Click **"Import data"**

4. Bengali text displays perfectly! ✅

5. **Download as Excel** if needed: **File** → **Download** → **Microsoft Excel (.xlsx)**

---

### Method 3: Use Text Editor (Quick View)

**For quick verification:**

Open in any UTF-8 text editor:
- **Notepad** (Windows) - File → Open → Select UTF-8 encoding
- **VS Code**
- **Notepad++**
- **Sublime Text**
- **Atom**

Bengali text displays correctly immediately!

---

Congratulations! The project is done.