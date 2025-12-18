#!/usr/bin/env python3
"""
Command-line interface for Whisper transcription service.
Can be used as an alternative to Jupyter notebooks.
"""
import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.transcription import Transcriber
from src.utils.hardware import print_system_info


def main():
    parser = argparse.ArgumentParser(
        description='Transcribe audio files using OpenAI Whisper'
    )
    parser.add_argument(
        'audio_file',
        nargs='?',
        type=Path,
        help='Path to audio file (or leave empty for batch processing)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default=None,
        choices=['tiny', 'base', 'small', 'medium', 'large-v2', 'large-v3'],
        help='Model size (default: auto-detect based on hardware)'
    )
    parser.add_argument(
        '--device',
        type=str,
        choices=['cuda', 'mps', 'cpu'],
        default=None,
        help='Device to use (default: auto-detect)'
    )
    parser.add_argument(
        '--language',
        type=str,
        default=None,
        help='Language code (e.g., en, zh, ja). Default: auto-detect'
    )
    parser.add_argument(
        '--formats',
        nargs='+',
        default=['txt', 'json'],
        choices=['txt', 'json', 'srt', 'vtt'],
        help='Output formats (default: txt json)'
    )
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Process all files in audio/input/ directory'
    )
    parser.add_argument(
        '--move',
        action='store_true',
        help='Move processed files to audio/processed/'
    )
    parser.add_argument(
        '--info',
        action='store_true',
        help='Show system information and exit'
    )
    
    args = parser.parse_args()
    
    # Show system info if requested
    if args.info:
        print_system_info()
        return
    
    # Initialize transcriber
    transcriber = Transcriber(
        model_size=args.model,
        device=args.device,
        language=args.language
    )
    
    # Batch processing
    if args.batch or args.audio_file is None:
        print("🔄 Starting batch processing...")
        results = transcriber.transcribe_batch(
            output_formats=args.formats,
            move_after_processing=args.move
        )
        print(f"\n✅ Processed {len(results)} file(s)")
    
    # Single file processing
    elif args.audio_file:
        if not args.audio_file.exists():
            print(f"❌ Error: File not found: {args.audio_file}")
            sys.exit(1)
        
        print(f"🔄 Transcribing: {args.audio_file.name}")
        result = transcriber.transcribe_file(
            args.audio_file,
            output_formats=args.formats,
            move_after_processing=args.move
        )
        
        print(f"\n✅ Transcription complete!")
        print(f"   Language: {result['metadata']['language']}")
        print(f"   Duration: {result['metadata']['duration']:.2f}s")
        print(f"   Processing time: {result['metadata']['transcription_time']:.2f}s")
        print(f"\n📝 Text preview:\n{result['text'][:200]}...")


if __name__ == '__main__':
    main()

