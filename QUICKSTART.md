# Quick Start Guide

## 🚀 Setup (One-time)

```bash
# 1. Install uv (one-time, if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Create virtual environment
uv venv

# 3. Activate environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 4. Install project dependencies
uv pip install -e ".[jupyter]"

# 5. Install PyTorch
uv pip install torch torchaudio
```

## 📝 Usage

### Jupyter Notebook (Recommended for exploration)

```bash
# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Start Jupyter
jupyter notebook

# Open: notebooks/transcribe_audio.ipynb
# Place audio files in: audio/input/
```

### Command Line Interface

```bash
# Activate virtual environment
source .venv/bin/activate

# Transcribe a single file
python src/cli.py audio/input/my_audio.mp3

# Batch process all files
python src/cli.py --batch

# Show system information
python src/cli.py --info
```

## 📁 File Organization

1. **Place audio files**: `audio/input/`
2. **Find transcriptions**: `transcriptions/`
   - `txt/` - Plain text files
   - `json/` - Full metadata
   - `srt/` - Subtitles
   - `vtt/` - WebVTT

## 🎯 Common Tasks

### Transcribe a single file
```bash
python src/cli.py audio/input/meeting.mp3
```

### Process all files in batch
```bash
python src/cli.py --batch
```

### Get all formats (txt, json, srt, vtt)
```bash
python src/cli.py audio/input/meeting.mp3 --formats txt json srt vtt
```

### Use specific model size
```bash
python src/cli.py audio/input/meeting.mp3 --model large-v3
```

### Force CPU usage
```bash
python src/cli.py audio/input/meeting.mp3 --device cpu
```

## 🔍 Troubleshooting

**FFmpeg not found?**
```bash
# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg
```

**Out of memory?**
- Use smaller model: `--model base` or `--model small`
- Process shorter files
- Use CPU: `--device cpu`

**Check your hardware:**
```bash
python src/cli.py --info
```

