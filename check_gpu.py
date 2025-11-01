import torch

print("="*60)
print("GPU DETECTION CHECK")
print("="*60)

cuda_available = torch.cuda.is_available()
print(f"\nCUDA Available: {cuda_available}")

if cuda_available:
    print(f"GPU Count: {torch.cuda.device_count()}")
    print(f"Current Device: {torch.cuda.current_device()}")
    print(f"GPU Name: {torch.cuda.get_device_name(0)}")
    print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.1f} GB")
    print(f"CUDA Version: {torch.version.cuda}")
    print(f"\n✅ Your GPU is ready for training!")
else:
    print("\n❌ No GPU detected!")
    print("Possible issues:")
    print("  1. CUDA not installed")
    print("  2. PyTorch installed without CUDA support")
    print("  3. GPU drivers not installed")
    print("\nTo install PyTorch with CUDA:")
    print("  pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")

print("="*60)
