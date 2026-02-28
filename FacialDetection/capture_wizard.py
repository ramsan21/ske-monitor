#!/usr/bin/env python3
"""
Interactive Face Capture Wizard
Easy guided workflow to capture faces and train the model
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from face_capture import FaceCapture
from face_recognizer import FaceRecognizer


def print_header(title):
    """Print a formatted header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def main():
    """Main wizard function"""
    print_header("👤 FACIAL RECOGNITION - CAPTURE WIZARD")
    
    print("This wizard will help you:")
    print("  1. Capture face images for each person")
    print("  2. View captured data")
    print("  3. Train the recognition model")
    print("  4. Test recognition\n")
    
    while True:
        print("\n📋 MAIN MENU")
        print("  1. Add new person (capture faces)")
        print("  2. View captured faces")
        print("  3. Train model")
        print("  4. Exit")
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == '1':
            capture_person()
        elif choice == '2':
            view_captured()
        elif choice == '3':
            train_model_interactive()
        elif choice == '4':
            print("\n✓ Goodbye!")
            break
        else:
            print("❌ Invalid option. Please try again.")


def capture_person():
    """Interactive person capture"""
    print_header("📸 CAPTURE FACES FOR NEW PERSON")
    
    name = input("Enter person's name: ").strip()
    
    if not name:
        print("❌ Name cannot be empty")
        return
    
    try:
        count_str = input("How many images to capture? (default: 10): ").strip()
        count = int(count_str) if count_str else 10
    except ValueError:
        print("❌ Invalid number")
        return
    
    if count < 1 or count > 100:
        print("❌ Please enter a number between 1 and 100")
        return
    
    try:
        camera_str = input("Which camera? (default: 0): ").strip()
        camera = int(camera_str) if camera_str else 0
    except ValueError:
        print("❌ Invalid camera index")
        return
    
    # Start capture
    capture = FaceCapture()
    captured = capture.capture_faces_for_person(name, camera, count)
    
    if captured > 0:
        print(f"\n✓ Successfully captured {captured} images!")
        print(f"  Stored in: data/train/{name}/")
    else:
        print(f"\n❌ No images captured")


def view_captured():
    """View captured faces summary"""
    print_header("📊 CAPTURED FACES SUMMARY")
    
    capture = FaceCapture()
    people = capture.list_captured_faces()
    
    if not people:
        print("❌ No captured faces found yet")
        print("   Start by capturing faces for people (Option 1)")
        return
    
    capture.display_captured_summary()
    
    # Ask if user wants to see details
    show_detail = input("Show details for each person? (y/n): ").strip().lower()
    
    if show_detail == 'y':
        for name, data in sorted(people.items()):
            print(f"\n  📁 {name}:")
            for i, image in enumerate(data['images'][:3], 1):
                print(f"     {i}. {image}")
            if len(data['images']) > 3:
                print(f"     ... and {len(data['images'])-3} more")


def train_model_interactive():
    """Interactive model training"""
    print_header("🧠 TRAIN RECOGNITION MODEL")
    
    capture = FaceCapture()
    people = capture.list_captured_faces()
    
    if not people:
        print("❌ No captured faces found!")
        print("   Please capture faces first (Option 1)")
        return
    
    print("Current dataset:")
    total_images = 0
    for name, data in sorted(people.items()):
        total_images += data['count']
        status = "✓ Good" if data['count'] >= 10 else "⚠ Low"
        print(f"  {status}: {name:<20} {data['count']:3d} images")
    
    print(f"\nTotal: {total_images} images\n")
    
    if total_images < 10:
        print("⚠️  Warning: Minimum 10 images recommended for good results")
        print(f"   Current: {total_images} images")
    
    confirm = input("\nProceed with training? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("❌ Training cancelled")
        return
    
    print("\n🔄 Training in progress...")
    print("   This may take a moment...\n")
    
    try:
        recognizer = FaceRecognizer()
        recognizer.train_on_directory('data/train/')
        
        print(f"\n✓ Training complete!")
        print(f"  Model saved to: models/known_faces.pkl")
        print(f"  Ready to use for recognition!")
    except Exception as e:
        print(f"\n❌ Training failed: {e}")


def interactive_mode():
    """Alternative: Simple sequential capture"""
    print_header("🎯 QUICK CAPTURE MODE")
    
    people_names = []
    
    print("Enter names of people to capture (empty line to finish):\n")
    
    while True:
        name = input(f"Person {len(people_names)+1}: ").strip()
        if not name:
            break
        people_names.append(name)
    
    if not people_names:
        print("❌ No names entered")
        return
    
    print(f"\n✓ Ready to capture for: {', '.join(people_names)}")
    
    capture = FaceCapture()
    
    for name in people_names:
        confirm = input(f"\nCapture images for '{name}'? (y/n): ").strip().lower()
        if confirm == 'y':
            captured = capture.capture_faces_for_person(name, camera_index=0, num_images=10)
            if captured == 0:
                print(f"⚠️  Skipped {name}")
        else:
            print(f"⏭️  Skipped {name}")
    
    # Final summary
    capture.display_captured_summary()
    
    train = input("\nTrain model now? (y/n): ").strip().lower()
    if train == 'y':
        recognizer = FaceRecognizer()
        recognizer.train_on_directory('data/train/')
        print("✓ Training complete!")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user")
        sys.exit(0)
