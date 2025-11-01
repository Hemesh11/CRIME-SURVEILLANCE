"""
Camera Diagnostic Script
Tests camera availability and permissions
"""
import cv2
import sys

print("=" * 60)
print("CAMERA DIAGNOSTIC TEST")
print("=" * 60)

def test_camera(camera_id):
    """Test if a camera is available and working"""
    print(f"\n[TEST] Attempting to open camera {camera_id}...")
    
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        print(f"[FAIL] Camera {camera_id} could not be opened")
        return False
    
    print(f"[OK] Camera {camera_id} opened successfully")
    
    # Try to read a frame
    print(f"[TEST] Reading frame from camera {camera_id}...")
    ret, frame = cap.read()
    
    if not ret or frame is None:
        print(f"[FAIL] Could not read frame from camera {camera_id}")
        cap.release()
        return False
    
    print(f"[OK] Frame captured successfully!")
    print(f"      Frame shape: {frame.shape}")
    print(f"      Frame dtype: {frame.dtype}")
    
    # Try to read multiple frames
    success_count = 0
    for i in range(5):
        ret, frame = cap.read()
        if ret and frame is not None:
            success_count += 1
    
    print(f"[INFO] Successfully read {success_count}/5 test frames")
    
    cap.release()
    return success_count > 0

def check_opencv_info():
    """Display OpenCV build information"""
    print("\n" + "=" * 60)
    print("OPENCV INFORMATION")
    print("=" * 60)
    print(f"OpenCV Version: {cv2.__version__}")
    print(f"Build Info:")
    build_info = cv2.getBuildInformation()
    # Print relevant video I/O info
    for line in build_info.split('\n'):
        if 'Video I/O' in line or 'MSMF' in line or 'DSHOW' in line:
            print(f"  {line}")

def main():
    check_opencv_info()
    
    print("\n" + "=" * 60)
    print("TESTING CAMERA SOURCES")
    print("=" * 60)
    
    working_cameras = []
    
    # Test first 3 camera indices
    for cam_id in range(3):
        if test_camera(cam_id):
            working_cameras.append(cam_id)
    
    # Test with DSHOW backend (sometimes works better on Windows)
    print("\n" + "=" * 60)
    print("TESTING WITH DSHOW BACKEND")
    print("=" * 60)
    
    for cam_id in range(2):
        print(f"\n[TEST] Attempting camera {cam_id} with DSHOW backend...")
        cap = cv2.VideoCapture(cam_id, cv2.CAP_DSHOW)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"[OK] Camera {cam_id} works with DSHOW!")
                print(f"      Frame shape: {frame.shape}")
                working_cameras.append(f"{cam_id}_DSHOW")
            else:
                print(f"[FAIL] Camera {cam_id} opened with DSHOW but cannot read frames")
        else:
            print(f"[FAIL] Camera {cam_id} with DSHOW could not be opened")
        
        cap.release()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if working_cameras:
        print(f"[SUCCESS] Found {len(working_cameras)} working camera(s): {working_cameras}")
        print("\nRECOMMENDATION:")
        if any('DSHOW' in str(cam) for cam in working_cameras):
            print("  Use DSHOW backend: cv2.VideoCapture(0, cv2.CAP_DSHOW)")
        else:
            print(f"  Use camera index: {working_cameras[0]}")
    else:
        print("[ERROR] No working cameras found!")
        print("\nTROUBLESHOOTING STEPS:")
        print("  1. Check Windows Settings > Privacy & Security > Camera")
        print("  2. Allow desktop apps to access camera")
        print("  3. Close other apps using camera (Zoom, Teams, Skype, etc.)")
        print("  4. Try unplugging and replugging USB camera")
        print("  5. Check Device Manager > Cameras > Ensure driver is working")
        print("  6. Restart your computer")
    
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[CRITICAL ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nPress Enter to exit...")
        input()
