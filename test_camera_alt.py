"""
Alternative: Use video file instead of camera
Run this if camera permissions are blocked
"""
import cv2
import os

# Try to open camera
print("Testing camera access...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if cap.isOpened():
    ret, frame = cap.read()
    if ret:
        print("✅ Camera works! No need for video file.")
        cap.release()
        exit(0)
    else:
        print("⚠️ Camera opened but can't read frames")
else:
    print("❌ Camera blocked or not available")

cap.release()

print("\n" + "="*60)
print("SOLUTION: Use a test video file instead")
print("="*60)
print("\nWould you like to:")
print("1. Download a sample video for testing")
print("2. Use your own video file")
print("3. Try to fix camera permissions")
print("\nEnter choice (1-3):")

choice = input().strip()

if choice == "1":
    print("\n📥 Downloading sample video...")
    # You can add video download logic here
    print("Copy any video file to: datasets/sample_videos/test.mp4")
    print("Then modify src/web/app.py line 70:")
    print("  self.direct_capture = cv2.VideoCapture('datasets/sample_videos/test.mp4')")
elif choice == "3":
    print("\n🔧 To fix camera permissions:")
    print("1. Win + I → Privacy & Security → Camera")
    print("2. Enable 'Let desktop apps access your camera'")
    print("3. Close any apps using camera (Zoom, Teams, etc.)")
    print("4. Restart Python")
