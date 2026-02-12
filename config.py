"""
Configuration File
Edit this file to customize pipeline settings without changing the main code.
"""

# ============================================================================
# VIDEO SETTINGS
# ============================================================================

# Your YouTube video URL(s)
# You can add multiple videos here
VIDEOS = [
    {
        'url': 'https://youtu.be/0TvH67Af3fk?si=924XWjDPzwMINYbS',
        'speaker': 'speaker1'
    },
    # Add more videos like this:
    # {
    #     'url': 'https://youtu.be/ANOTHER_VIDEO_ID',
    #     'speaker': 'speaker2'
    # },
]

# ============================================================================
# AUDIO SETTINGS
# ============================================================================

# Sample rate (Hz) - DO NOT CHANGE unless you know what you're doing
SAMPLE_RATE = 22050

# Output directory
OUTPUT_DIR = 'output'

# ============================================================================
# SEGMENT SETTINGS
# ============================================================================

# Minimum segment duration (seconds)
MIN_SEGMENT_DURATION = 2.0

# Maximum segment duration (seconds)
MAX_SEGMENT_DURATION = 15.0

# ============================================================================
# SILENCE DETECTION SETTINGS
# ============================================================================

# Minimum silence length for split (milliseconds)
# Lower = more splits, Higher = fewer splits
MIN_SILENCE_LEN = 400

# Silence threshold (dBFS)
# Lower (e.g., -40) = detect quieter silence, Higher (e.g., -30) = only detect very quiet parts
SILENCE_THRESH = -38

# Keep this much silence at edges of segments (milliseconds)
KEEP_SILENCE = 100

# ============================================================================
# WHISPER SETTINGS
# ============================================================================

# Whisper model to use
# Options: 'tiny', 'base', 'small', 'medium', 'large', 'large-v2', 'large-v3'
# 'large-v3' = best accuracy but slower
# 'medium' = good balance of speed and accuracy
# 'base' = fast but less accurate
WHISPER_MODEL = 'large-v3'

# Language code for transcription
# 'bn' = Bengali, 'en' = English, 'hi' = Hindi, etc.
LANGUAGE = 'bn'

# ============================================================================
# NOISE REDUCTION SETTINGS
# ============================================================================

# Proportion of noise to reduce (0.0 to 1.0)
# Lower = gentler (more natural sounding), Higher = more aggressive
NOISE_REDUCE_PROP = 0.8

# Use stationary noise reduction
# False = better for speech, True = better for constant background noise
STATIONARY_NOISE = False

# ============================================================================
# NORMALIZATION SETTINGS
# ============================================================================

# Target loudness level (0.0 to 1.0)
# 0.1 = approximately -20 dBFS (good for speech)
TARGET_LOUDNESS = 0.1

# ============================================================================
# ADVANCED SETTINGS
# ============================================================================

# Resume from last run (skip already downloaded videos)
RESUME_MODE = True

# Show detailed progress messages
VERBOSE = True

# Number of segments to process (None = all, or set a number for testing)
MAX_SEGMENTS = None  # Set to 10 to only process first 10 segments for testing
