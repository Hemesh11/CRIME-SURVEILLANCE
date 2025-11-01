"""
SIMPLE CAMERA VIEWER - NO AI, NO FLASK, JUST CAMERA
Run this standalone to view your camera feed
"""
import cv2
import sys

print("="*60)
print("SIMPLE CAMERA VIEWER")
print("="*60)
print("\nPress 'q' to quit")
print("Press 's' to take screenshot")
print("="*60)

# Try different camera backends
backends = [
    (cv2.CAP_DSHOW, "DirectShow (Windows)"),
    (cv2.CAP_MSMF, "Media Foundation"),
    (cv2.CAP_ANY, "Auto-detect")
]

cap = None
for backend, name in backends:
    print(f"\nTrying: {name}")
    cap = cv2.VideoCapture(0, backend)
    
    if cap.isOpened():
        ret, test_frame = cap.read()
        if ret and test_frame is not None:
            print(f"✅ SUCCESS with {name}")
            print(f"   Resolution: {test_frame.shape[1]}x{test_frame.shape[0]}")
            break
        else:
            print(f"❌ {name} opened but can't read frames")
            cap.release()
            cap = None
    else:
        print(f"❌ {name} failed to open")
        cap = None

if cap is None or not cap.isOpened():
    print("\n" + "="*60)
    print("ERROR: NO CAMERA AVAILABLE!")
    print("="*60)
    print("\nPossible solutions:")
    print("1. Close all apps using camera (Zoom, Teams, etc.)")
    print("2. Check Windows Settings > Privacy > Camera")
    print("3. Reconnect your camera")
    print("4. Restart your computer")
    print("="*60)
    input("\nPress Enter to exit...")
    sys.exit(1)

print("\n✅ Camera ready! Opening window...")
print("="*60 + "\n")

screenshot_count = 0

try:
    while True:
        ret, frame = cap.read()
        
        if not ret or frame is None:
            print("⚠️ Failed to read frame")
            continue
        
        # Add FPS counter
        cv2.putText(frame, 'Press Q to quit | S for screenshot', 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Show the frame
        cv2.imshow('Simple Camera Viewer', frame)
        
        # Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q') or key == ord('Q'):
            print("\n👋 Quitting...")
            break
        elif key == ord('s') or key == ord('S'):
            screenshot_count += 1
            filename = f'screenshot_{screenshot_count}.jpg'
            cv2.imwrite(filename, frame)
            print(f"📸 Screenshot saved: {filename}")

except KeyboardInterrupt:
    print("\n\n⚠️ Interrupted by user")
except Exception as e:
    print(f"\n\n❌ Error: {e}")
finally:
    cap.release()
    cv2.destroyAllWindows()
    print("\n✅ Camera released")
    print("="*60)
