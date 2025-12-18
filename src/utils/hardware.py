"""
Hardware detection and optimization utilities for Whisper transcription.
Supports Apple Silicon (MPS) and NVIDIA CUDA acceleration.
"""
import platform
import torch


def detect_device():
    """
    Detect the best available device for Whisper model inference.
    
    Note: MPS (Apple Silicon) has known compatibility issues with Whisper,
    so we default to CPU for stability. CUDA works well.
    
    Returns:
        str: Device type ('cuda', 'mps', or 'cpu')
        torch.device: PyTorch device object
    """
    if torch.cuda.is_available():
        device_type = 'cuda'
        device = torch.device('cuda')
        print(f"✓ CUDA detected: {torch.cuda.get_device_name(0)}")
    elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        # MPS has known issues with Whisper (NaN values in decoding)
        # Use CPU for stability, or user can force MPS if they want to try
        device_type = 'cpu'
        device = torch.device('cpu')
        print(f"⚠ Apple Silicon (MPS) detected, but using CPU for Whisper stability")
        print(f"   (MPS has known compatibility issues with Whisper)")
        print(f"   To force MPS, set device='mps' explicitly")
    else:
        device_type = 'cpu'
        device = torch.device('cpu')
        print(f"⚠ Using CPU (no GPU acceleration available)")
    
    return device_type, device


def get_optimal_model_size(device_type, available_memory_gb=None):
    """
    Suggest optimal Whisper model size based on available hardware.
    
    Args:
        device_type: Device type ('cuda', 'mps', or 'cpu')
        available_memory_gb: Available GPU memory in GB (optional)
    
    Returns:
        str: Recommended model size
    """
    if device_type == 'cuda':
        if available_memory_gb and available_memory_gb >= 10:
            return 'large-v3'
        elif available_memory_gb and available_memory_gb >= 6:
            return 'large-v2'
        else:
            return 'medium'
    elif device_type == 'mps':
        # Apple Silicon typically has unified memory
        return 'medium'  # Good balance for M1/M2/M3
    else:
        return 'base'  # CPU-friendly


def print_system_info():
    """Print system information for debugging."""
    print("=" * 60)
    print("System Information")
    print("=" * 60)
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Processor: {platform.processor()}")
    print(f"Python: {platform.python_version()}")
    print(f"PyTorch: {torch.__version__}")
    
    device_type, device = detect_device()
    print(f"Device: {device_type} ({device})")
    
    if device_type == 'cuda':
        print(f"CUDA Version: {torch.version.cuda}")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    elif device_type == 'mps':
        print("Apple Silicon acceleration enabled")
    
    print("=" * 60)

