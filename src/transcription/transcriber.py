"""
Main transcription module using OpenAI Whisper.
"""
import whisper
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import time

from ..utils.hardware import detect_device, get_optimal_model_size
from ..utils.file_handler import FileHandler


class Transcriber:
    """Main transcription class using OpenAI Whisper."""
    
    def __init__(
        self,
        model_size: str = None,
        device: str = None,
        language: str = None,
        task: str = 'transcribe'
    ):
        """
        Initialize the transcriber.
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large-v2, large-v3)
                       If None, will auto-detect based on hardware
            device: Device to use ('cuda', 'mps', 'cpu'). If None, will auto-detect
            language: Language code (e.g., 'en', 'zh'). If None, will auto-detect
            task: 'transcribe' or 'translate'
        """
        if device is None:
            self.device_type, self.device = detect_device()
        else:
            import torch
            self.device_type = device
            self.device = torch.device(device)
            # Warn if user forces MPS (known compatibility issues)
            if device == 'mps':
                print("⚠ Warning: MPS has known compatibility issues with Whisper")
                print("   You may encounter NaN errors. Consider using 'cpu' instead.")
        
        # Auto-select model size if not specified
        if model_size is None:
            model_size = get_optimal_model_size(self.device_type)
            print(f"📦 Using model size: {model_size}")
        
        self.model_size = model_size
        self.language = language
        self.task = task
        self.model = None
        self.file_handler = FileHandler()
    
    def load_model(self):
        """Load the Whisper model."""
        if self.model is None:
            print(f"🔄 Loading Whisper model '{self.model_size}'...")
            start_time = time.time()
            
            self.model = whisper.load_model(
                self.model_size,
                device=self.device_type
            )
            
            load_time = time.time() - start_time
            print(f"✓ Model loaded in {load_time:.2f} seconds")
    
    def transcribe_file(
        self,
        audio_path: Path,
        output_formats: List[str] = None,
        move_after_processing: bool = False,
        **whisper_kwargs
    ) -> Dict:
        """
        Transcribe a single audio file.
        
        Args:
            audio_path: Path to audio file
            output_formats: List of formats to save ('txt', 'json', 'srt', 'vtt')
            move_after_processing: Whether to move file to processed directory
            **whisper_kwargs: Additional arguments to pass to whisper.transcribe()
        
        Returns:
            Dictionary with transcription results
        """
        if self.model is None:
            self.load_model()
        
        print(f"\n{'='*60}")
        print(f"Transcribing: {audio_path.name}")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        # Transcribe
        result = self.model.transcribe(
            str(audio_path),
            language=self.language,
            task=self.task,
            **whisper_kwargs
        )
        
        transcription_time = time.time() - start_time
        audio_duration = result.get('duration', 0)
        
        print(f"✓ Transcription completed in {transcription_time:.2f} seconds")
        if audio_duration > 0:
            speed_factor = audio_duration / transcription_time
            print(f"✓ Processing speed: {speed_factor:.2f}x real-time")
        
        # Extract text and segments
        text = result.get('text', '').strip()
        segments = result.get('segments', [])
        
        # Prepare metadata
        metadata = {
            'model': self.model_size,
            'device': self.device_type,
            'language': result.get('language', 'unknown'),
            'duration': audio_duration,
            'transcription_time': transcription_time,
            'audio_path': str(audio_path)
        }
        
        # Save transcription
        if output_formats is None:
            output_formats = ['txt', 'json']
        
        self.file_handler.save_transcription(
            filename=audio_path.name,
            text=text,
            segments=segments,
            metadata=metadata,
            formats=output_formats
        )
        
        # Move processed file if requested
        if move_after_processing:
            self.file_handler.move_processed_audio(audio_path)
        
        return {
            'text': text,
            'segments': segments,
            'metadata': metadata,
            'result': result
        }
    
    def transcribe_batch(
        self,
        audio_files: List[Path] = None,
        output_formats: List[str] = None,
        move_after_processing: bool = False,
        **whisper_kwargs
    ) -> List[Dict]:
        """
        Transcribe multiple audio files.
        
        Args:
            audio_files: List of audio file paths. If None, uses all files in input directory
            output_formats: List of formats to save
            move_after_processing: Whether to move files after processing
            **whisper_kwargs: Additional arguments for whisper.transcribe()
        
        Returns:
            List of transcription result dictionaries
        """
        if audio_files is None:
            audio_files = self.file_handler.get_audio_files()
        
        if not audio_files:
            print("⚠ No audio files found in input directory")
            return []
        
        print(f"\n📋 Found {len(audio_files)} audio file(s) to transcribe")
        
        results = []
        for i, audio_file in enumerate(audio_files, 1):
            print(f"\n[{i}/{len(audio_files)}] Processing: {audio_file.name}")
            try:
                result = self.transcribe_file(
                    audio_file,
                    output_formats=output_formats,
                    move_after_processing=move_after_processing,
                    **whisper_kwargs
                )
                results.append(result)
            except Exception as e:
                print(f"❌ Error transcribing {audio_file.name}: {str(e)}")
                results.append({
                    'error': str(e),
                    'audio_path': str(audio_file)
                })
        
        print(f"\n{'='*60}")
        print(f"✓ Batch transcription complete: {len(results)} file(s) processed")
        print(f"{'='*60}")
        
        return results

