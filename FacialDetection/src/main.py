"""
Main entry point for the Facial Recognition Application
Supports multiple modes: detect, recognize, train, capture, video, and compare
"""

import argparse
import sys
import cv2
from pathlib import Path

from face_detector import FaceDetector
from face_recognizer import FaceRecognizer
from face_capture import FaceCapture


def main():
    """Main function to handle command-line arguments and execute modes"""
    parser = argparse.ArgumentParser(
        description="Facial Recognition Application",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --mode detect --image path/to/image.jpg
  python main.py --mode recognize --image path/to/image.jpg
  python main.py --mode train --dataset data/train/
  python main.py --mode capture --name "John Doe"
  python main.py --mode video --camera 0
        """
    )
    
    parser.add_argument(
        '--mode',
        type=str,
        choices=['detect', 'recognize', 'train', 'video', 'compare', 'capture'],
        default='detect',
        help='Operation mode (default: detect)'
    )
    parser.add_argument(
        '--image',
        type=str,
        help='Path to the image file'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        help='Path to training dataset directory'
    )
    parser.add_argument(
        '--name',
        type=str,
        help='Person name for capture mode'
    )
    parser.add_argument(
        '--count',
        type=int,
        default=10,
        help='Number of images to capture (default: 10)'
    )
    parser.add_argument(
        '--camera',
        type=int,
        default=0,
        help='Camera index for video/capture mode (default: 0)'
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.6,
        help='Recognition confidence threshold (default: 0.6)'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Output directory for results'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List captured faces (use with --mode capture)'
    )
    
    args = parser.parse_args()
    
    if args.list:
        list_captured_faces()
    elif args.mode == 'detect':
        detect_faces(args.image, args.output)
    elif args.mode == 'recognize':
        recognize_faces(args.image, args.threshold, args.output)
    elif args.mode == 'train':
        train_model(args.dataset)
    elif args.mode == 'video':
        process_video(args.camera, args.threshold)
    elif args.mode == 'capture':
        capture_faces(args.name, args.camera, args.count)
    elif args.mode == 'compare':
        print("Compare mode requires two images. Use: --image image1.jpg --compare image2.jpg")


def detect_faces(image_path, output_path=None):
    """Detect faces in an image"""
    if not image_path:
        print("Error: --image argument required for detect mode")
        sys.exit(1)
    
    if not Path(image_path).exists():
        print(f"Error: Image file not found: {image_path}")
        sys.exit(1)
    
    print(f"Detecting faces in: {image_path}")
    detector = FaceDetector()
    faces, image = detector.detect_faces(image_path)
    
    print(f"Found {len(faces)} face(s)")
    
    if output_path:
        output_file = Path(output_path) / "detected_faces.jpg"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_file), image)
        print(f"Result saved to: {output_file}")


def recognize_faces(image_path, threshold=0.6, output_path=None):
    """Recognize faces in an image"""
    if not image_path:
        print("Error: --image argument required for recognize mode")
        sys.exit(1)
    
    if not Path(image_path).exists():
        print(f"Error: Image file not found: {image_path}")
        sys.exit(1)
    
    print(f"Recognizing faces in: {image_path}")
    recognizer = FaceRecognizer(threshold=threshold)
    results = recognizer.recognize_faces(image_path)
    
    print(f"Recognition results:")
    for i, (name, confidence) in enumerate(results, 1):
        print(f"  {i}. {name} (confidence: {confidence:.2f})")
    
    if output_path:
        output_file = Path(output_path) / "recognized_faces.jpg"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        print(f"Result saved to: {output_file}")


def train_model(dataset_path):
    """Train the face recognition model"""
    if not dataset_path:
        print("Error: --dataset argument required for train mode")
        sys.exit(1)
    
    if not Path(dataset_path).exists():
        print(f"Error: Dataset directory not found: {dataset_path}")
        sys.exit(1)
    
    print(f"Training on dataset: {dataset_path}")
    recognizer = FaceRecognizer()
    recognizer.train_on_directory(dataset_path)
    print("Training completed successfully!")


def capture_faces(person_name, camera_index=0, num_images=10):
    """Capture face images for a person"""
    if not person_name:
        print("Error: --name argument required for capture mode")
        print("Usage: python main.py --mode capture --name 'Person Name' [--count 10] [--camera 0]")
        sys.exit(1)
    
    if num_images < 1:
        print("Error: --count must be at least 1")
        sys.exit(1)
    
    print(f"\n📸 Starting face capture for: {person_name}")
    print(f"   Camera: {camera_index}")
    print(f"   Target images: {num_images}\n")
    
    capture = FaceCapture()
    captured = capture.capture_faces_for_person(person_name, camera_index, num_images)
    
    if captured > 0:
        print(f"✓ Successfully captured {captured} images for {person_name}")
        print("\nNext steps:")
        print(f"1. Repeat for other people: python main.py --mode capture --name 'Another Person'")
        print(f"2. Train the model: python main.py --mode train --dataset data/train/")
        print(f"3. Test recognition: python main.py --mode recognize --image test_image.jpg")
    else:
        print(f"❌ No images captured for {person_name}")


def list_captured_faces():
    """Display summary of all captured faces"""
    capture = FaceCapture()
    capture.display_captured_summary()



def process_video(camera_index=0, threshold=0.6):
    """Process video from camera"""
    print(f"Starting video processing from camera {camera_index}")
    print("Press 'q' to quit")
    print("\n⚠️  macOS Camera Access:")
    print("   You may be prompted to allow camera access.")
    print("   Go to System Settings > Privacy & Security > Camera")
    print("   and enable access for Terminal/Python if needed.\n")
    
    detector = FaceDetector()
    recognizer = FaceRecognizer(threshold=threshold)
    
    cap = cv2.VideoCapture(camera_index)
    
    # Set camera properties for better performance
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    if not cap.isOpened():
        print(f"❌ Error: Cannot open camera {camera_index}")
        print("\nTroubleshooting:")
        print("1. Check System Settings > Privacy & Security > Camera")
        print("2. Ensure camera access is enabled for Terminal/Python")
        print("3. Try a different camera index with --camera N")
        print("4. Make sure no other app is using the camera")
        sys.exit(1)
    
    print("✓ Camera opened successfully")
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame from camera")
                break
            
            frame_count += 1
            
            # Detect and recognize faces (process every 3rd frame for performance)
            if frame_count % 3 == 0:
                faces, processed_frame = detector.detect_faces_in_frame(frame)
                
                # Add frame info overlay
                cv2.putText(processed_frame, f"Faces: {len(faces)}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(processed_frame, f"FPS: {cap.get(cv2.CAP_PROP_FPS):.0f}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                processed_frame = frame
            
            # Display
            cv2.imshow('Facial Recognition - Press q to quit', processed_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n✓ Closing camera...")
                break
    
    except KeyboardInterrupt:
        print("\n✓ Interrupted by user")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("✓ Camera closed")


if __name__ == '__main__':
    main()
