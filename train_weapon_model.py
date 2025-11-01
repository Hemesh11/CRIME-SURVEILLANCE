"""
Train Weapon Detection Model using YOLOv8
This will train a custom model to detect knives and pistols
"""
import os
import sys
from pathlib import Path
from ultralytics import YOLO
import torch

def main():
    import argparse

    parser = argparse.ArgumentParser(description='Train weapon detection model (non-interactive options)')
    parser.add_argument('--choice', type=str, help='Model choice: 1..4')
    parser.add_argument('--epochs', type=int, help='Number of epochs')
    parser.add_argument('--batch', type=int, help='Batch size')
    parser.add_argument('--imgsz', type=int, help='Image size')
    parser.add_argument('--yes', action='store_true', help='Auto-confirm and start training')
    args = parser.parse_args()

    print("="*70)
    print("WEAPON DETECTION MODEL TRAINING")
    print("="*70)

    # Check GPU availability
    if torch.cuda.is_available():
        device = 'cuda'
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"\n🚀 GPU DETECTED: {gpu_name}")
        print(f"   GPU Memory: {gpu_memory:.1f} GB")
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   ✅ Training will use GPU for faster performance!")
    else:
        device = 'cpu'
        print(f"\n⚠️  No GPU detected - training will use CPU (slower)")
        print(f"   Consider using Google Colab or cloud GPU for faster training")

    # Paths
    dataset_path = Path("datasets/weapons")
    data_yaml = dataset_path / "data.yaml"

    if not data_yaml.exists():
        print(f"\n❌ ERROR: data.yaml not found at {data_yaml}")
        print("Please ensure the weapon dataset is downloaded and extracted")
        sys.exit(1)

    print(f"\n✅ Dataset found: {dataset_path}")
    print(f"✅ Config file: {data_yaml}")

    # Check if images exist
    train_images = dataset_path / "train" / "images"
    if not train_images.exists() or len(list(train_images.glob("*.jpg"))) == 0:
        print(f"\n❌ ERROR: No training images found in {train_images}")
        sys.exit(1)

    num_train = len(list(train_images.glob("*.jpg")))
    print(f"✅ Training images found: {num_train}")

    # Model selection
    print("\n" + "="*70)
    print("SELECT BASE MODEL:")
    print("="*70)
    print("1. YOLOv8n (nano)   - Fastest, smallest   [RECOMMENDED for CPU]")
    print("2. YOLOv8s (small)  - Balanced")
    print("3. YOLOv8m (medium) - More accurate, slower")
    print("4. YOLOv8l (large)  - Best accuracy, very slow")

    # allow non-interactive selection via CLI
    if args.choice:
        choice = str(args.choice)
        print(f"\nSelected via CLI: {choice}")
    else:
        choice = input("\nEnter choice (1-4) [default: 1]: ").strip() or "1"

    model_map = {
        "1": "yolov8n.pt",
        "2": "yolov8s.pt", 
        "3": "yolov8m.pt",
        "4": "yolov8l.pt"
    }

    base_model = model_map.get(choice, "yolov8n.pt")
    print(f"\n✅ Selected: {base_model}")

    # Adjust batch size for GPU memory (4GB = RTX 3050 Laptop)
    if device == 'cuda':
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        print(f"\n💡 GPU Memory: {gpu_memory:.1f} GB")
        
        # Recommend batch size based on model and GPU memory
        if gpu_memory <= 4:  # RTX 3050 Laptop (4GB)
            if choice == "1":  # nano
                recommended_batch = "32"
                print(f"   Recommended batch size: 32-48 (nano model on 4GB GPU)")
            elif choice == "2":  # small
                recommended_batch = "16"
                print(f"   Recommended batch size: 16-24 (small model on 4GB GPU)")
            elif choice == "3":  # medium
                recommended_batch = "8"
                print(f"   ⚠️  Medium model needs smaller batch on 4GB GPU")
                print(f"   Recommended batch size: 4-8 (to avoid out-of-memory)")
            else:  # large
                recommended_batch = "4"
                print(f"   ⚠️  Large model is too big for 4GB GPU!")
                print(f"   Recommended batch size: 2-4 (or use smaller model)")
        else:  # 6GB+ GPU
            recommended_batch = "16"
            print(f"   Recommended: 32-64 for nano/small, 16-32 for medium/large")
    else:
        recommended_batch = "16"

    # Training parameters
    print("\n" + "="*70)
    print("TRAINING CONFIGURATION:")
    print("="*70)

    # allow non-interactive params
    if args.epochs:
        epochs = int(args.epochs)
    else:
        epochs = input("Number of training epochs [default: 50]: ").strip() or "50"
        epochs = int(epochs)

    if args.batch:
        batch_size = int(args.batch)
    else:
        batch_size = input(f"Batch size [default: {recommended_batch}]: ").strip() or recommended_batch
        batch_size = int(batch_size)

    if args.imgsz:
        img_size = int(args.imgsz)
    else:
        img_size = input("Image size [default: 640]: ").strip() or "640"
        img_size = int(img_size)

    print(f"""
Training Settings:
  Base Model: {base_model}
  Device: {device.upper()} {"🚀" if device == 'cuda' else "🐌"}
  Epochs: {epochs}
  Batch Size: {batch_size}
  Image Size: {img_size}
  Dataset: {data_yaml}
  Classes: knife, pistol
""")

    if args.yes:
        confirm = 'y'
        print('\nAuto-confirm enabled via --yes')
    else:
        confirm = input("Start training? (y/n) [y]: ").strip().lower() or "y"

    if confirm != 'y':
        print("\n❌ Training cancelled")
        sys.exit(0)

    print("\n" + "="*70)
    print("STARTING TRAINING...")
    print("="*70)
    if device == 'cuda':
        print("\n🚀 GPU Training - Expected time: 5-15 minutes")
    else:
        print("\n⏳ CPU Training - Expected time: 30-60 minutes")
    print("📊 Training progress will be shown below:\n")

    try:
        # Load pre-trained model
        model = YOLO(base_model)

        # Adaptive training with OOM handling and mixed precision fallback
        attempts = 3
        batch_current = int(batch_size)
        use_half = False

        for attempt in range(1, attempts + 1):
            print(f"\n--- Training attempt {attempt} (batch={batch_current}, half={use_half}) ---")

            # If GPU fragmentation is an issue, set this env var before training
            if device == 'cuda':
                os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'max_split_size_mb:128')

            try:
                results = model.train(
                    data=str(data_yaml),
                    epochs=epochs,
                    imgsz=img_size,
                    batch=batch_current,
                    name='weapon_detector',
                    project='models/weapon_detection',
                    patience=10,  # Early stopping
                    save=True,
                    device=device,  # Auto-detected: 'cuda' for GPU or 'cpu'
                    half=use_half,
                    workers=min(4, os.cpu_count() or 4),
                    verbose=True
                )
                # success -> break out
                break

            except RuntimeError as e:
                msg = str(e).lower()
                # Check for CUDA OOM and retry with safer settings
                if 'out of memory' in msg or 'cuda error' in msg:
                    print("\n⚠️ CUDA OOM detected during training attempt.")
                    # free cache and retry with smaller batch / half precision
                    if device == 'cuda':
                        try:
                            import torch as _torch
                            _torch.cuda.empty_cache()
                        except Exception:
                            pass

                    # If we already tried half precision, just reduce batch further
                    if not use_half:
                        use_half = True
                        batch_current = max(1, batch_current // 2)
                        print(f"Retrying with half precision and batch={batch_current}...")
                    else:
                        batch_current = max(1, batch_current // 2)
                        print(f"Retrying with batch={batch_current} (already using half)...")

                    # short pause before retry
                    import time as _time
                    _time.sleep(2)
                    continue
                else:
                    # re-raise unknown runtime errors
                    raise
        
        print("\n" + "="*70)
        print("✅ TRAINING COMPLETED!")
        print("="*70)
        
        # Find the best model
        best_model = Path("models/weapon_detection/weapon_detector/weights/best.pt")
        
        if best_model.exists():
            print(f"\n✅ Best model saved at: {best_model}")
            print(f"\n📊 Model can detect: knife, pistol")
            print(f"\nTo use this model:")
            print(f"  1. Update config to use: {best_model}")
            print(f"  2. Enable weapon detection in dashboard")
        else:
            print("\n⚠️ Warning: Best model not found at expected location")
            print("Check models/weapon_detection/ folder for output")
        
        print("\n" + "="*70)
        print("NEXT STEPS:")
        print("="*70)
        print("1. Test the model: python test_weapon_model.py")
        print("2. Integrate into surveillance system")
        print("3. Adjust confidence threshold if needed")
        print("="*70)

    except KeyboardInterrupt:
        print("\n\n⚠️ Training interrupted by user")
        print("Partial training progress may be saved")
    except Exception as e:
        print(f"\n\n❌ Training failed with error:")
        print(f"{e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n" + "="*70)
        print("Training session ended")
        print("="*70)


if __name__ == '__main__':
    main()
