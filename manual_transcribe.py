"""
Manual Transcription Helper
Use this script to manually transcribe audio segments that failed automatic transcription.
"""

from pathlib import Path
import os
import platform


def play_audio(audio_file):
    """
    Play audio file using system default player
    
    Args:
        audio_file: Path to audio file
    """
    system = platform.system()
    
    try:
        if system == "Windows":
            os.startfile(str(audio_file))
        elif system == "Darwin":  # macOS
            os.system(f'open "{audio_file}"')
        else:  # Linux
            os.system(f'xdg-open "{audio_file}"')
    except Exception as e:
        print(f"   ⚠️ Could not auto-play audio: {e}")
        print(f"   Please manually open: {audio_file}")


def manual_transcription_mode():
    """
    Interactive mode for manually transcribing audio files
    """
    output_dir = Path("output")
    csv_file = output_dir / "metadata.csv"
    wavs_dir = output_dir / "wavs"
    
    if not csv_file.exists():
        print("❌ No metadata.csv file found!")
        print("   Make sure you've run pipeline.py first.")
        return
    
    # Read existing metadata
    entries = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split('|')
            if len(parts) >= 3:
                entries.append({
                    'filename': parts[0],
                    'transcription': parts[1],
                    'speaker': parts[2]
                })
    
    # Find entries without transcription
    empty_entries = [(i, e) for i, e in enumerate(entries) if not e['transcription']]
    
    if not empty_entries:
        print("✅ All segments already have transcriptions!")
        return
    
    print("\n" + "=" * 60)
    print("🎤 Manual Transcription Mode")
    print("=" * 60)
    print(f"\nFound {len(empty_entries)} segments without transcription")
    print("\nInstructions:")
    print("  1. Listen to each audio segment")
    print("  2. Type what you hear")
    print("  3. Press Enter to save")
    print("  4. Type 'SKIP' to skip a segment")
    print("  5. Type 'QUIT' to exit and save progress")
    print("\n" + "=" * 60 + "\n")
    
    for i, (idx, entry) in enumerate(empty_entries):
        audio_path = wavs_dir / entry['filename']
        
        print(f"\n📝 Segment {i+1}/{len(empty_entries)}")
        print(f"   File: {entry['filename']}")
        print(f"   Speaker: {entry['speaker']}")
        
        # Try to play audio
        print(f"\n   🔊 Playing audio...")
        play_audio(audio_path)
        
        print(f"\n   Type the transcription (or 'SKIP' to skip, 'QUIT' to exit):")
        transcription = input("   > ").strip()
        
        if transcription.upper() == 'QUIT':
            print("\n⏹️  Exiting and saving progress...")
            break
        elif transcription.upper() == 'SKIP':
            print("   ⏭️  Skipped")
            continue
        elif transcription:
            entries[idx]['transcription'] = transcription
            print("   ✅ Transcription saved!")
        else:
            print("   ⚠️ Empty transcription, skipping")
    
    # Rewrite the entire metadata file
    with open(csv_file, 'w', encoding='utf-8', newline='') as f:
        for entry in entries:
            line = f"{entry['filename']}|{entry['transcription']}|{entry['speaker']}\n"
            f.write(line)
    
    # Count remaining empty transcriptions
    remaining = sum(1 for e in entries if not e['transcription'])
    
    print("\n" + "=" * 60)
    print("✅ Manual transcription session complete!")
    print("=" * 60)
    print(f"\n📊 Status:")
    print(f"   Total segments: {len(entries)}")
    print(f"   Transcribed: {len(entries) - remaining}")
    print(f"   Remaining: {remaining}")
    
    if remaining > 0:
        print(f"\n💡 Run this script again to continue transcribing")


if __name__ == "__main__":
    manual_transcription_mode()
