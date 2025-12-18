# Whisper Transcription Service

A scalable audio transcription service using OpenAI's Whisper model, designed to handle large volumes of audio files with automatic hardware acceleration support (Apple Silicon MPS, NVIDIA CUDA, or CPU).

## 🚀 Features

- **Automatic Hardware Detection**: Optimizes for Apple Silicon (MPS), NVIDIA CUDA, or CPU
- **Batch Processing**: Transcribe multiple audio files automatically
- **Multiple Output Formats**: TXT, JSON, SRT (subtitles), VTT (WebVTT)
- **Scalable Architecture**: Designed to evolve into a web service or API
- **Progress Tracking**: Real-time progress and performance metrics
- **Language Auto-Detection**: Automatically detects audio language
- **LLM-Ready Output**: Text files optimized for consumption by Large Language Models

## 📁 Project Structure

```
whisper/
├── notebooks/              # Jupyter notebooks for transcription
│   └── transcribe_audio.ipynb
├── src/                   # Source code (ready for app/service expansion)
│   ├── transcription/     # Core transcription logic
│   │   └── transcriber.py
│   └── utils/             # Utility modules
│       ├── hardware.py    # Hardware detection & optimization
│       └── file_handler.py # File management utilities
├── audio/                 # Audio file directories
│   ├── input/            # Place audio files here for transcription
│   └── processed/        # Processed files (optional)
├── transcriptions/        # Transcription outputs
│   ├── txt/             # Plain text transcriptions
│   ├── json/            # JSON with full metadata
│   ├── srt/             # Subtitle format (SRT)
│   └── vtt/             # WebVTT format
├── config/               # Configuration files
│   └── config.yaml
├── tests/                # Test files (for future expansion)
├── pyproject.toml        # Modern Python project config (primary)
├── requirements.txt      # Legacy dependencies (for compatibility)
├── setup_project.py     # Cross-platform setup script
├── README.md            # This file
└── QUICKSTART.md        # Quick reference guide
```

## 🛠️ Installation

### Prerequisites

- Python 3.12 or higher (3.14 recommended for development)
- FFmpeg (for audio processing)
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt-get install ffmpeg` or `sudo yum install ffmpeg`
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### Setup

**Recommended: Using `uv` (fastest and modern)**

```bash
# 1. Install uv (one-time, if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Install project (creates .venv automatically)
cd /Users/ray/play/whisper
uv pip install -e ".[jupyter]"

# 3. Activate environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 4. Install PyTorch based on your hardware:
# For Apple Silicon (M1/M2/M3):
uv pip install torch torchaudio

# For NVIDIA CUDA:
# uv pip install torch torchaudio --index-url https://download.pytorch.org/whisper/stable/cu118

# For CPU only:
# uv pip install torch torchaudio
```

**Alternative: Using Python setup script (cross-platform)**

```bash
# Automatically detects system and installs everything
python setup_project.py
```

**Alternative: Using `pip` manually**

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e ".[jupyter]"
pip install torch torchaudio  # Note: If using uv, use 'uv pip install' instead
```

## 📖 Usage

### Quick Start

See [QUICKSTART.md](QUICKSTART.md) for a concise guide.

### Option 1: Jupyter Notebook (Recommended for exploration)

1. **Start Jupyter Notebook:**
   ```bash
   jupyter notebook
   ```

2. **Open the transcription notebook:**
   - Navigate to `notebooks/transcribe_audio.ipynb`

3. **Place your audio files:**
   - Copy audio files to `audio/input/` directory
   - Supported formats: MP3, WAV, M4A (including iPhone Voice Memos), FLAC, OGG, WEBM, MP4, MOV

4. **Run the notebook cells:**
   - The notebook will automatically detect your hardware
   - Choose single file or batch processing
   - View results in the `transcriptions/` directory

### Option 2: Command Line Interface

```bash
# Activate virtual environment
source venv/bin/activate

# Transcribe a single file
python src/cli.py audio/input/my_audio.mp3

# Batch process all files
python src/cli.py --batch

# With custom options
python src/cli.py audio/input/my_audio.mp3 --model medium --formats txt json srt

# Show system information
python src/cli.py --info
```

### Option 3: Programmatic Usage

```python
from src.transcription import Transcriber
from pathlib import Path

# Initialize transcriber (auto-detects hardware)
transcriber = Transcriber(
    model_size=None,  # Auto-select based on hardware
    device=None,      # Auto-detect (CUDA/MPS/CPU)
    language=None     # Auto-detect language
)

# Transcribe a single file
audio_file = Path("audio/input/my_audio.mp3")
result = transcriber.transcribe_file(
    audio_file,
    output_formats=['txt', 'json', 'srt', 'vtt']
)

# Or process all files in batch
results = transcriber.transcribe_batch(
    output_formats=['txt', 'json']
)
```

## 🎯 Model Selection

The system automatically selects the optimal model size based on your hardware:

- **CUDA (High-end GPU)**: `large-v3` or `large-v2`
- **CUDA (Mid-range GPU)**: `medium`
- **Apple Silicon**: `medium` (good balance)
- **CPU**: `base` (faster processing)

You can override this by specifying `model_size`:
- `tiny` - Fastest, least accurate
- `base` - Good balance for CPU
- `small` - Better accuracy
- `medium` - High accuracy (recommended for MPS/CUDA)
- `large-v2` - Best accuracy (requires 10GB+ GPU memory)
- `large-v3` - Latest, best accuracy (requires 10GB+ GPU memory)

## 📤 Output Formats

### TXT (Plain Text)
Simple text file with the transcription, perfect for LLM consumption.

### JSON
Complete transcription data including:
- Full text
- Segments with timestamps
- Metadata (model, device, language, duration, etc.)

### SRT (SubRip Subtitles)
Standard subtitle format for video players.

### VTT (WebVTT)
Web-based subtitle format for HTML5 video.

## 🔧 Configuration

Edit `config/config.yaml` to customize:
- Model size and device preferences
- Output formats
- Whisper parameters (temperature, beam size, etc.)
- File paths

## 🚀 Future Expansion to App/Service

The architecture is designed for easy expansion:

1. **API Service**: Add FastAPI/Flask in `src/api/`
2. **Web Interface**: Add frontend in `src/web/` or separate `frontend/` directory
3. **Database**: Add database models in `src/models/`
4. **Task Queue**: Integrate Celery/RQ for async processing
5. **Authentication**: Add user management in `src/auth/`

The modular structure allows incremental expansion without major refactoring.

## 🐛 Troubleshooting

### FFmpeg Not Found
```bash
# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Verify installation
ffmpeg -version
```

### CUDA Out of Memory
- Use a smaller model size (`medium` instead of `large-v3`)
- Process shorter audio files
- Reduce `beam_size` parameter

### Apple Silicon Issues
- Ensure PyTorch 2.0+ is installed
- MPS backend is automatically used if available
- If issues occur, force CPU: `device='cpu'`

### Slow Processing
- Ensure GPU acceleration is working (check system info output)
- Use smaller model for faster processing
- Consider `faster-whisper` package (see requirements.txt comments)

## 📝 License

This project uses OpenAI Whisper, which is licensed under MIT License.

## 🤝 Contributing

This is a personal project, but suggestions and improvements are welcome!

## 📚 Resources

- [OpenAI Whisper GitHub](https://github.com/openai/whisper)
- [Whisper Paper](https://arxiv.org/abs/2212.04356)
- [PyTorch Documentation](https://pytorch.org/docs/stable/index.html)
- [Quick Start Guide](QUICKSTART.md) - Fast reference


