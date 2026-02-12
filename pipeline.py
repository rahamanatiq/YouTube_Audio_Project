"""
YouTube Audio Processing Pipeline
This pipeline downloads, splits, cleans, and transcribes audio from YouTube videos.
"""

import os
import csv
import json
import numpy as np
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import split_on_silence, detect_nonsilent
import yt_dlp
import noisereduce as nr
import soundfile as sf
from scipy.io import wavfile
import warnings
warnings.filterwarnings('ignore')

# Try to import Whisper for transcription
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("⚠️ Whisper not available. Manual transcription mode will be used.")


class YouTubeAudioPipeline:
    """Main pipeline class for processing YouTube audio"""
    
    def __init__(self, output_dir="output", sample_rate=22050):
        """
        Initialize the pipeline
        
        Args:
            output_dir: Directory to save all outputs
            sample_rate: Audio sample rate (22050 Hz as per requirements)
        """
        self.output_dir = Path(output_dir)
        self.wavs_dir = self.output_dir / "wavs"
        self.raw_audio_dir = self.output_dir / "raw_audio"
        self.sample_rate = sample_rate
        
        # Create directories
        self.wavs_dir.mkdir(parents=True, exist_ok=True)
        self.raw_audio_dir.mkdir(parents=True, exist_ok=True)
        
        # Parameters from the PDF
        self.min_segment_duration = 2000  # 2 seconds in milliseconds
        self.max_segment_duration = 15000  # 15 seconds in milliseconds
        self.min_silence_len = 400  # 400 ms
        self.silence_thresh = -38  # -38 dBFS
        
        # Tracking
        self.downloaded_videos = self._load_downloaded_videos()
        self.segment_counter = 0
        
        # Load Whisper model if available
        self.whisper_model = None
        if WHISPER_AVAILABLE:
            print("🔄 Loading Whisper model (large-v3 for best accuracy)...")
            self.whisper_model = whisper.load_model("large-v3")
            print("✅ Whisper model loaded!")
    
    def _load_downloaded_videos(self):
        """Load list of already downloaded videos"""
        cache_file = self.output_dir / "downloaded_videos.json"
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        return []
    
    def _save_downloaded_videos(self):
        """Save list of downloaded videos"""
        cache_file = self.output_dir / "downloaded_videos.json"
        with open(cache_file, 'w') as f:
            json.dump(self.downloaded_videos, f, indent=2)
    
    def download_audio(self, url, speaker_name="speaker1"):
        """
        Download audio from YouTube URL
        
        Args:
            url: YouTube video URL
            speaker_name: Name to assign to this speaker
            
        Returns:
            Path to downloaded audio file or None if already downloaded
        """
        # Check if already downloaded
        if url in self.downloaded_videos:
            print(f"⏭️  Video already downloaded, skipping: {url}")
            return None
        
        print(f"📥 Downloading audio from: {url}")
        
        # Output filename
        output_file = self.raw_audio_dir / f"{speaker_name}_raw.wav"
        
        # yt-dlp options
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': str(self.raw_audio_dir / f'{speaker_name}_temp.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'wav',
            }],
            'postprocessor_args': [
                '-ar', str(self.sample_rate),  # Sample rate
                '-ac', '1',  # Mono
            ],
            'quiet': False,
            'no_warnings': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Rename the file
            temp_file = self.raw_audio_dir / f'{speaker_name}_temp.wav'
            if temp_file.exists():
                temp_file.rename(output_file)
            
            # Mark as downloaded
            self.downloaded_videos.append(url)
            self._save_downloaded_videos()
            
            print(f"✅ Audio downloaded: {output_file}")
            return output_file
            
        except Exception as e:
            print(f"❌ Error downloading audio: {e}")
            return None
    
    def split_on_silence_smart(self, audio_segment):
        """
        Split audio on silence with smart merging and re-splitting
        
        Args:
            audio_segment: pydub AudioSegment
            
        Returns:
            List of audio segments
        """
        print("🔪 Splitting audio on silence...")
        
        # First split on silence
        chunks = split_on_silence(
            audio_segment,
            min_silence_len=self.min_silence_len,
            silence_thresh=self.silence_thresh,
            keep_silence=100  # Keep 100ms of silence at edges
        )
        
        print(f"   Initial split: {len(chunks)} segments")
        
        # Process chunks: merge short ones, split long ones
        processed_chunks = []
        temp_chunk = None
        
        for chunk in chunks:
            duration = len(chunk)
            
            # If chunk is too short, merge with next
            if duration < self.min_segment_duration:
                if temp_chunk is None:
                    temp_chunk = chunk
                else:
                    temp_chunk += chunk
                
                # Check if merged chunk is now long enough
                if len(temp_chunk) >= self.min_segment_duration:
                    processed_chunks.append(temp_chunk)
                    temp_chunk = None
            
            # If chunk is too long, split it
            elif duration > self.max_segment_duration:
                # Split into smaller pieces
                num_splits = int(np.ceil(duration / self.max_segment_duration))
                split_duration = duration // num_splits
                
                for i in range(num_splits):
                    start = i * split_duration
                    end = min((i + 1) * split_duration, duration)
                    processed_chunks.append(chunk[start:end])
            
            # Perfect size
            else:
                if temp_chunk is not None:
                    processed_chunks.append(temp_chunk)
                    temp_chunk = None
                processed_chunks.append(chunk)
        
        # Add any remaining temp chunk
        if temp_chunk is not None and len(temp_chunk) >= self.min_segment_duration:
            processed_chunks.append(temp_chunk)
        
        print(f"   Final segments: {len(processed_chunks)}")
        return processed_chunks
    
    def trim_silence(self, audio_segment):
        """
        Trim leading and trailing silence from audio segment
        
        Args:
            audio_segment: pydub AudioSegment
            
        Returns:
            Trimmed AudioSegment
        """
        # Detect non-silent parts
        nonsilent_ranges = detect_nonsilent(
            audio_segment,
            min_silence_len=100,
            silence_thresh=self.silence_thresh
        )
        
        if not nonsilent_ranges:
            return audio_segment
        
        # Get first and last non-silent parts
        start_trim = nonsilent_ranges[0][0]
        end_trim = nonsilent_ranges[-1][1]
        
        return audio_segment[start_trim:end_trim]
    
    def clean_audio(self, audio_data, sample_rate):
        """
        Clean audio using noise reduction and normalization
        
        Args:
            audio_data: numpy array of audio data
            sample_rate: sample rate of the audio
            
        Returns:
            Cleaned audio as numpy array
        """
        # Apply noise reduction (gentle settings to preserve natural sound)
        reduced_noise = nr.reduce_noise(
            y=audio_data,
            sr=sample_rate,
            stationary=False,  # Better for speech
            prop_decrease=0.8,  # Gentle reduction
        )
        
        # Normalize loudness to -20 dBFS (good for speech)
        max_val = np.abs(reduced_noise).max()
        if max_val > 0:
            target_level = 0.1  # -20 dBFS roughly
            reduced_noise = reduced_noise * (target_level / max_val)
        
        # Ensure 16-bit PCM range
        reduced_noise = np.clip(reduced_noise, -1.0, 1.0)
        
        return reduced_noise
    
    def transcribe_audio(self, audio_file):
        """
        Transcribe audio using Whisper or manual input
        
        Args:
            audio_file: Path to audio file
            
        Returns:
            Transcription text or None if failed
        """
        if self.whisper_model is not None:
            try:
                # Use Whisper for transcription
                result = self.whisper_model.transcribe(
                    str(audio_file),
                    language="bn",  # Bengali
                    fp16=False,
                    word_timestamps=False
                )
                transcription = result["text"].strip()
                
                if transcription:
                    return transcription
                else:
                    return None
                    
            except Exception as e:
                print(f"   ⚠️ Whisper transcription failed: {e}")
                return None
        else:
            # Manual transcription mode
            return None
    
    def process_video(self, url, speaker_name="speaker1"):
        """
        Process a single video through the entire pipeline
        
        Args:
            url: YouTube URL
            speaker_name: Speaker identifier
            
        Returns:
            List of metadata entries (filename, transcription, speaker)
        """
        metadata_entries = []
        
        # Step 1: Download audio
        audio_file = self.download_audio(url, speaker_name)
        if audio_file is None:
            print("⚠️ Skipping video (already processed or download failed)")
            return metadata_entries
        
        # Step 2: Load audio
        print("🔊 Loading audio file...")
        audio = AudioSegment.from_wav(audio_file)
        
        # Step 3: Split on silence
        segments = self.split_on_silence_smart(audio)
        
        print(f"🎬 Processing {len(segments)} segments...")
        
        # Step 4-5: Process each segment
        for i, segment in enumerate(segments):
            print(f"\n📝 Segment {i+1}/{len(segments)}")
            
            # Trim silence
            segment = self.trim_silence(segment)
            
            # Skip if too short after trimming
            if len(segment) < self.min_segment_duration:
                print("   ⏭️  Skipping (too short after trimming)")
                continue
            
            # Export to numpy for processing
            samples = np.array(segment.get_array_of_samples(), dtype=np.float32)
            samples = samples / (2**15)  # Normalize to -1 to 1
            
            # Clean audio
            print("   🧹 Cleaning audio...")
            cleaned_samples = self.clean_audio(samples, self.sample_rate)
            
            # Convert back to 16-bit PCM
            cleaned_samples_int16 = (cleaned_samples * 32767).astype(np.int16)
            
            # Save cleaned audio
            output_filename = f"audio_{self.segment_counter:06d}.wav"
            output_path = self.wavs_dir / output_filename
            
            wavfile.write(
                output_path,
                self.sample_rate,
                cleaned_samples_int16
            )
            
            print(f"   💾 Saved: {output_filename}")
            
            # Transcribe
            print("   🎤 Transcribing...")
            transcription = self.transcribe_audio(output_path)
            
            if transcription:
                print(f"   ✅ Transcription: {transcription[:50]}...")
                metadata_entries.append({
                    'filename': output_filename,
                    'transcription': transcription,
                    'speaker': speaker_name
                })
                self.segment_counter += 1
            else:
                print("   ⚠️ Transcription failed, segment will need manual transcription")
                # Still save the entry but with empty transcription for manual filling
                metadata_entries.append({
                    'filename': output_filename,
                    'transcription': '',
                    'speaker': speaker_name
                })
                self.segment_counter += 1
        
        return metadata_entries
    
    def save_metadata(self, metadata_entries, append=True):
        """
        Save metadata to CSV file
        
        Args:
            metadata_entries: List of metadata dictionaries
            append: Whether to append to existing file or overwrite
        """
        csv_file = self.output_dir / "metadata.csv"
        mode = 'a' if append and csv_file.exists() else 'w'
        
        with open(csv_file, mode, encoding='utf-8', newline='') as f:
            for entry in metadata_entries:
                # Pipe-delimited format as per requirements
                line = f"{entry['filename']}|{entry['transcription']}|{entry['speaker']}\n"
                f.write(line)
        
        print(f"\n✅ Metadata saved to: {csv_file}")


def main():
    """Main function to run the pipeline"""
    
    # Try to load config file, fall back to defaults
    try:
        import config
        videos = config.VIDEOS
        output_dir = config.OUTPUT_DIR
    except ImportError:
        # Default config
        videos = [{
            'url': 'https://youtu.be/0TvH67Af3fk?si=924XWjDPzwMINYbS',
            'speaker': 'speaker1'
        }]
        output_dir = "output"
    
    print("=" * 60)
    print("YouTube Audio Processing Pipeline")
    print("=" * 60)
    
    # Initialize pipeline
    pipeline = YouTubeAudioPipeline(output_dir=output_dir)
    
    all_metadata = []
    
    # Process all videos
    for i, video_info in enumerate(videos):
        video_url = video_info['url']
        speaker_name = video_info['speaker']
        
        print(f"\n🎯 Processing video {i+1}/{len(videos)}: {video_url}\n")
        metadata = pipeline.process_video(video_url, speaker_name)
        all_metadata.extend(metadata)
        
        # Save metadata after each video (append mode for multiple videos)
        pipeline.save_metadata(metadata, append=(i > 0))
    
    # Check if manual transcription is needed
    empty_count = sum(1 for entry in all_metadata if not entry['transcription'])
    
    if empty_count > 0 and not WHISPER_AVAILABLE:
        print(f"\n⚠️ {empty_count} segments need manual transcription")
        print("Run: python manual_transcribe.py")
    
    print("\n" + "=" * 60)
    print("✅ Pipeline Complete!")
    print("=" * 60)
    print(f"\n📁 Output directory: {pipeline.output_dir}")
    print(f"🎵 Audio segments: {pipeline.wavs_dir}")
    print(f"📋 Metadata: {pipeline.output_dir / 'metadata.csv'}")
    print(f"\n🎉 Total segments created: {len(all_metadata)}")
    
    if len(all_metadata) > 0:
        print(f"\n💡 Next steps:")
        print(f"   1. Check metadata.csv to verify transcriptions")
        print(f"   2. Run 'python create_submission.py' to create ZIP file")
        print(f"   3. Push code to GitHub and share the link")


if __name__ == "__main__":
    main()
