#!/usr/bin/env python3
"""
Setup script for Whisper Transcription Service.
Cross-platform Python alternative to shell scripts.
"""
import os
import platform
import subprocess
import sys
from pathlib import Path


def run_command(cmd, check=True, shell=False):
    """Run a command and return success status."""
    try:
        if isinstance(cmd, str):
            cmd = cmd.split()
        result = subprocess.run(
            cmd,
            check=check,
            shell=shell,
            capture_output=True,
            text=True
        )
        return True, result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return False, e.stderr.strip()


def check_command_exists(cmd):
    """Check if a command exists in PATH."""
    if platform.system() == "Windows":
        check_cmd = f"where {cmd}"
    else:
        check_cmd = f"which {cmd}"
    
    success, _ = run_command(check_cmd, check=False, shell=True)
    return success


def detect_system():
    """Detect system type for PyTorch installation."""
    system = platform.system()
    machine = platform.machine()
    
    if system == "Darwin":
        if machine == "arm64":
            return "apple_silicon"
        else:
            return "intel_mac"
    elif check_command_exists("nvidia-smi"):
        return "nvidia_cuda"
    else:
        return "cpu"


def get_pytorch_install_command():
    """Get the appropriate PyTorch installation command."""
    system_type = detect_system()
    
    if system_type == "nvidia_cuda":
        return [
            "pip", "install", "torch", "torchaudio",
            "--index-url", "https://download.pytorch.org/whisper/stable/cu118"
        ]
    else:
        return ["pip", "install", "torch", "torchaudio"]


def main():
    print("🚀 Setting up Whisper Transcription Service...")
    print()
    
    # Check Python version
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print(f"✓ Python version: {python_version}")
    
    # Check if virtual environment exists
    venv_path = Path("venv")
    if not venv_path.exists():
        print("📦 Creating virtual environment...")
        success, output = run_command([sys.executable, "-m", "venv", "venv"])
        if success:
            print("✓ Virtual environment created")
        else:
            print(f"❌ Failed to create virtual environment: {output}")
            sys.exit(1)
    else:
        print("✓ Virtual environment already exists")
    
    # Determine pip path
    if platform.system() == "Windows":
        pip_path = venv_path / "Scripts" / "pip.exe"
        python_path = venv_path / "Scripts" / "python.exe"
    else:
        pip_path = venv_path / "bin" / "pip"
        python_path = venv_path / "bin" / "python"
    
    # Upgrade pip
    print("⬆️  Upgrading pip...")
    run_command([str(python_path), "-m", "pip", "install", "--upgrade", "pip"], check=False)
    
    # Detect system and install appropriate PyTorch
    print("🔍 Detecting system configuration...")
    system_type = detect_system()
    
    system_messages = {
        "apple_silicon": "🍎 Detected Apple Silicon (M1/M2/M3)",
        "intel_mac": "💻 Detected Intel Mac",
        "nvidia_cuda": "🎮 Detected NVIDIA GPU",
        "cpu": "💻 Detected CPU-only system"
    }
    print(system_messages.get(system_type, "💻 Detected system"))
    
    print("📦 Installing PyTorch...")
    pytorch_cmd = get_pytorch_install_command()
    success, output = run_command([str(python_path)] + pytorch_cmd, check=False)
    if success:
        print("✓ PyTorch installed")
    else:
        print(f"⚠️  PyTorch installation had issues: {output}")
        print("   You may need to install PyTorch manually")
    
    # Install project dependencies
    print("📦 Installing project dependencies...")
    success, output = run_command(
        [str(pip_path), "install", "-e", ".[jupyter]"],
        check=False
    )
    if success:
        print("✓ Project dependencies installed")
    else:
        print(f"❌ Failed to install dependencies: {output}")
        sys.exit(1)
    
    # Check FFmpeg
    print("🔍 Checking FFmpeg installation...")
    if check_command_exists("ffmpeg"):
        success, output = run_command(["ffmpeg", "-version"], check=False)
        if success:
            version_line = output.split('\n')[0] if output else "found"
            print(f"✓ FFmpeg found: {version_line}")
        else:
            print("⚠️  FFmpeg found but version check failed")
    else:
        print("⚠️  FFmpeg not found!")
        print("   Please install FFmpeg:")
        if platform.system() == "Darwin":
            print("   - macOS: brew install ffmpeg")
        elif platform.system() == "Linux":
            print("   - Linux: sudo apt-get install ffmpeg")
        else:
            print("   - Windows: Download from https://ffmpeg.org")
    
    # Create necessary directories
    print("📁 Creating directories...")
    directories = [
        "audio/input",
        "audio/processed",
        "transcriptions/txt",
        "transcriptions/json",
        "transcriptions/srt",
        "transcriptions/vtt"
    ]
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    print("✓ Directories created")
    
    print()
    print("✅ Setup complete!")
    print()
    print("Next steps:")
    if platform.system() == "Windows":
        print("1. Activate virtual environment: venv\\Scripts\\activate")
    else:
        print("1. Activate virtual environment: source venv/bin/activate")
    print("2. Start Jupyter: jupyter notebook")
    print("3. Open notebooks/transcribe_audio.ipynb")
    print("4. Place audio files in audio/input/")
    print()


if __name__ == "__main__":
    main()

