"""
File handling utilities for audio and transcription management.
"""
import os
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class FileHandler:
    """Handles file operations for audio and transcription files."""
    
    def __init__(self, base_dir: str = None):
        """
        Initialize file handler with base directory.
        
        Args:
            base_dir: Base directory path (defaults to project root)
        """
        if base_dir is None:
            # Get project root (parent of src/)
            self.base_dir = Path(__file__).parent.parent.parent
        else:
            self.base_dir = Path(base_dir)
        
        self.audio_input_dir = self.base_dir / "audio" / "input"
        self.audio_processed_dir = self.base_dir / "audio" / "processed"
        self.transcriptions_dir = self.base_dir / "transcriptions"
        
        # Create directories if they don't exist
        self.audio_input_dir.mkdir(parents=True, exist_ok=True)
        self.audio_processed_dir.mkdir(parents=True, exist_ok=True)
        self.transcriptions_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories for different formats
        for fmt in ['txt', 'json', 'srt', 'vtt']:
            (self.transcriptions_dir / fmt).mkdir(parents=True, exist_ok=True)
    
    def get_audio_files(self, extensions: List[str] = None) -> List[Path]:
        """
        Get all audio files from input directory.
        
        Args:
            extensions: List of file extensions to include (default: common audio formats)
        
        Returns:
            List of audio file paths
        """
        if extensions is None:
            extensions = ['.mp3', '.wav', '.m4a', '.flac', '.ogg', '.webm', '.mp4', '.mov']
        
        audio_files = []
        for ext in extensions:
            audio_files.extend(self.audio_input_dir.glob(f"*{ext}"))
            audio_files.extend(self.audio_input_dir.glob(f"*{ext.upper()}"))
        
        return sorted(audio_files)
    
    def save_transcription(
        self,
        filename: str,
        text: str,
        segments: List[Dict] = None,
        metadata: Dict = None,
        formats: List[str] = None
    ):
        """
        Save transcription in multiple formats.
        
        Args:
            filename: Base filename (without extension)
            text: Transcribed text
            segments: List of segment dictionaries with timing info
            metadata: Additional metadata to save
            formats: List of formats to save ('txt', 'json', 'srt', 'vtt')
        """
        if formats is None:
            formats = ['txt', 'json']
        
        base_name = Path(filename).stem
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save plain text
        if 'txt' in formats:
            txt_path = self.transcriptions_dir / 'txt' / f"{base_name}_{timestamp}.txt"
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"✓ Saved text: {txt_path}")
        
        # Save JSON with full details
        if 'json' in formats:
            json_data = {
                'text': text,
                'segments': segments or [],
                'metadata': metadata or {},
                'timestamp': timestamp,
                'filename': filename
            }
            json_path = self.transcriptions_dir / 'json' / f"{base_name}_{timestamp}.json"
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
            print(f"✓ Saved JSON: {json_path}")
        
        # Save SRT subtitle format
        if 'srt' in formats and segments:
            srt_path = self.transcriptions_dir / 'srt' / f"{base_name}_{timestamp}.srt"
            self._save_srt(srt_path, segments)
            print(f"✓ Saved SRT: {srt_path}")
        
        # Save VTT subtitle format
        if 'vtt' in formats and segments:
            vtt_path = self.transcriptions_dir / 'vtt' / f"{base_name}_{timestamp}.vtt"
            self._save_vtt(vtt_path, segments)
            print(f"✓ Saved VTT: {vtt_path}")
    
    def _save_srt(self, path: Path, segments: List[Dict]):
        """Save segments in SRT subtitle format."""
        with open(path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                start = self._format_timestamp(segment.get('start', 0))
                end = self._format_timestamp(segment.get('end', 0))
                text = segment.get('text', '').strip()
                f.write(f"{i}\n{start} --> {end}\n{text}\n\n")
    
    def _save_vtt(self, path: Path, segments: List[Dict]):
        """Save segments in VTT subtitle format."""
        with open(path, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            for segment in segments:
                start = self._format_timestamp_vtt(segment.get('start', 0))
                end = self._format_timestamp_vtt(segment.get('end', 0))
                text = segment.get('text', '').strip()
                f.write(f"{start} --> {end}\n{text}\n\n")
    
    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        """Format timestamp for SRT (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    @staticmethod
    def _format_timestamp_vtt(seconds: float) -> str:
        """Format timestamp for VTT (HH:MM:SS.mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
    
    def move_processed_audio(self, source_path: Path):
        """
        Move processed audio file to processed directory.
        
        Args:
            source_path: Path to the audio file to move
        """
        if source_path.exists():
            dest_path = self.audio_processed_dir / source_path.name
            source_path.rename(dest_path)
            print(f"✓ Moved processed audio: {dest_path}")

