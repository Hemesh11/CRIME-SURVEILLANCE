"""
Test Weapon Detection Model
Tests the trained model on validation images or webcam
"""
import cv2
from ultralytics import YOLO
from pathlib import Path
import sys
import torch

def main():
    print("="*70)
    print("WEAPON DETECTION MODEL TESTER")
    print("="*70)

    # Check GPU
    if torch.cuda.is_available():
        device = 'cuda'
        print(f"\n🚀 GPU detected: {torch.cuda.get_device_name(0)}")
        print(f"   Testing will use GPU for faster inference")
    else:
        device = 'cpu'
        print(f"\n⚠️  Testing will use CPU")

    # Find trained model
    model_path = Path("models/weapon_detection/weapon_detector9/weights/best.pt")

    if not model_path.exists():
        print(f"\n❌ Trained model not found at: {model_path}")
        print("\nPlease train the model first using: python train_weapon_model.py")
        sys.exit(1)

    print(f"\n✅ Model found: {model_path}")

    # Load model
    print(f"\n⏳ Loading model on {device.upper()}...")
    model = YOLO(str(model_path))
    model.to(device)
    print(f"✅ Model loaded successfully on {device.upper()}!")

    # Test mode selection
    print("\n" + "="*70)
    print("SELECT TEST MODE:")
    print("="*70)
    print("1. Test on validation images")
    print("2. Test on webcam (real-time)")
    print("3. Test on single image")

    choice = input("\nEnter choice (1-3) [default: 1]: ").strip() or "1"

    if choice == "1":
        # Test on validation set
        print("\n⏳ Running validation...")
        val_images = Path("datasets/weapons/valid/images")
        
        if not val_images.exists():
            print(f"❌ Validation images not found at {val_images}")
            sys.exit(1)
        
        results = model.val(data='datasets/weapons/data.yaml')
        
        print("\n" + "="*70)
        print("VALIDATION RESULTS:")
        print("="*70)
        # Results.box.* may be numpy arrays (per-class) or scalars. Convert to sensible scalars for printing.
        try:
            import numpy as _np

            def _to_scalar(x):
                if x is None:
                    return None
                # torch tensors
                try:
                    if hasattr(x, 'item'):
                        return float(x.item())
                except Exception:
                    pass
                # numpy arrays or lists: return mean
                if isinstance(x, (_np.ndarray, list, tuple)):
                    try:
                        return float(_np.mean(x))
                    except Exception:
                        return float(x[0]) if len(x) > 0 else None
                # fallback
                try:
                    return float(x)
                except Exception:
                    return x

            p = _to_scalar(getattr(results.box, 'p', None))
            r = _to_scalar(getattr(results.box, 'r', None))
            map50 = _to_scalar(getattr(results.box, 'map50', None))
            map_all = _to_scalar(getattr(results.box, 'map', None))

            def _fmt(x):
                return f"{x:.3f}" if isinstance(x, (int, float)) else str(x)

            print(f"Precision: {_fmt(p)}")
            print(f"Recall: {_fmt(r)}")
            print(f"mAP50: {_fmt(map50)}")
            print(f"mAP50-95: {_fmt(map_all)}")
        except Exception as _e:
            # Fallback: print raw results
            print("Could not format metrics cleanly:", _e)
            try:
                print(results)
            except Exception:
                print("Result object not printable")
        print("="*70)

    elif choice == "2":
        # Real-time webcam detection
        print("\n⏳ Starting webcam...")
        print("\nControls:")
        print("  - Press 'q' to quit")
        print("  - Press 's' to save current frame")
        
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        if not cap.isOpened():
            print("❌ Cannot open webcam")
            sys.exit(1)
        
        print("✅ Webcam started")
        print("\n⚠️  Please show knife or pistol to camera for detection\n")
        
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Run detection every frame
            results = model(frame, conf=0.25, verbose=False)
            
            # Draw results on frame
            annotated = results[0].plot()
            
            # Show detection count
            detections = results[0].boxes
            if len(detections) > 0:
                print(f"Frame {frame_count}: Detected {len(detections)} weapon(s)", end='\r')
            
            cv2.imshow('Weapon Detection - Press Q to quit, S to save', annotated)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                save_path = f"detection_frame_{frame_count}.jpg"
                cv2.imwrite(save_path, annotated)
                print(f"\n✅ Saved frame to {save_path}")
            
            frame_count += 1
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"\n\n✅ Processed {frame_count} frames")

    elif choice == "3":
        # Test on single image
        image_path = input("\nEnter image path: ").strip()
        
        if not Path(image_path).exists():
            print(f"❌ Image not found: {image_path}")
            sys.exit(1)
        
        print(f"\n⏳ Processing {image_path}...")
        
        results = model(image_path, conf=0.25)
        
        # Show results
        img = results[0].plot()
        
        # Save result
        output_path = "weapon_detection_result.jpg"
        cv2.imwrite(output_path, img)
        
        print(f"✅ Detection complete!")
        print(f"✅ Result saved to: {output_path}")
        
        # Print detections
        detections = results[0].boxes
        print(f"\nDetected {len(detections)} weapon(s):")
        for box in detections:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = model.names[cls]
            print(f"  - {class_name}: {conf:.2%} confidence")
        
        # Display
        cv2.imshow('Detection Result - Press any key to close', img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    else:
        print("Invalid choice")
        sys.exit(1)

    print("\n" + "="*70)
    print("Testing complete!")
    print("="*70)


if __name__ == '__main__':
    main()
