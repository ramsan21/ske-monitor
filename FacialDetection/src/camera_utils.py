"""
Camera Utility Module
Handles camera access and diagnostics for the application
"""

import cv2
import sys


def check_camera_access(camera_index=0):
    """
    Check if camera is accessible
    
    Args:
        camera_index (int): Camera index to check
        
    Returns:
        bool: True if camera is accessible, False otherwise
    """
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        return False
    
    ret, frame = cap.read()
    cap.release()
    
    return ret and frame is not None


def list_available_cameras(max_index=10):
    """
    List all available cameras on the system
    
    Args:
        max_index (int): Maximum camera index to check
        
    Returns:
        List[int]: List of available camera indices
    """
    available_cameras = []
    
    for i in range(max_index):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                available_cameras.append(i)
            cap.release()
    
    return available_cameras


def get_camera_properties(camera_index=0):
    """
    Get camera properties
    
    Args:
        camera_index (int): Camera index
        
    Returns:
        dict: Camera properties if accessible, empty dict otherwise
    """
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        return {}
    
    properties = {
        'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'fps': cap.get(cv2.CAP_PROP_FPS),
        'backend': cap.get(cv2.CAP_PROP_BACKEND),
        'exposure': cap.get(cv2.CAP_PROP_EXPOSURE),
    }
    
    cap.release()
    
    return properties


def print_camera_diagnostics():
    """Print camera availability diagnostics"""
    print("\n" + "="*60)
    print("CAMERA DIAGNOSTICS FOR macOS")
    print("="*60)
    
    available = list_available_cameras()
    
    if not available:
        print("\n❌ No cameras detected!")
        print("\nTroubleshooting steps:")
        print("1. Check System Settings > Privacy & Security > Camera")
        print("2. Verify camera access is enabled for Terminal/Python")
        print("3. Check that no other app is exclusively using the camera")
        print("4. Try restarting the application")
        print("5. Grant full disk access to Terminal:")
        print("   - Settings > Privacy & Security > Full Disk Access")
        print("   - Add Terminal or Python to the list")
        return False
    
    print(f"\n✓ Found {len(available)} camera(s): {available}")
    
    for idx in available:
        print(f"\n📷 Camera {idx}:")
        props = get_camera_properties(idx)
        if props:
            print(f"   Resolution: {props['width']}x{props['height']}")
            print(f"   FPS: {props['fps']:.1f}")
            print(f"   Backend: {int(props['backend'])}")
        else:
            print("   ⚠️  Could not read properties")
    
    print("\n" + "="*60)
    print("To use camera with the app, run:")
    print("  python src/main.py --mode video --camera 0")
    print("="*60 + "\n")
    
    return True


def test_camera_stream(camera_index=0, duration_seconds=5):
    """
    Test camera stream for a specified duration
    
    Args:
        camera_index (int): Camera index to test
        duration_seconds (int): How long to stream (seconds)
    """
    print(f"\nTesting camera {camera_index} for {duration_seconds} seconds...")
    print("Press 'q' to stop early\n")
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Cannot open camera {camera_index}")
        return False
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    frame_count = 0
    success = False
    
    import time
    start_time = time.time()
    
    while time.time() - start_time < duration_seconds:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Failed to read frame")
            break
        
        frame_count += 1
        success = True
        
        # Add text to show it's working
        cv2.putText(frame, f"Frame: {frame_count}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "Press q to stop", (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow('Camera Test', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    if success:
        print(f"✓ Successfully captured {frame_count} frames")
        return True
    else:
        print("❌ Failed to capture frames")
        return False


if __name__ == '__main__':
    print_camera_diagnostics()
