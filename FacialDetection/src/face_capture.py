"""
Face Capture Module
Captures and saves faces from camera for training
"""

import cv2
import os
from pathlib import Path
from datetime import datetime


class FaceCapture:
    """Captures and saves faces from camera for training dataset"""
    
    def __init__(self, output_dir='data/train'):
        """
        Initialize FaceCapture
        
        Args:
            output_dir (str): Base directory to save captured faces
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.face_detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def capture_faces_for_person(self, person_name, camera_index=0, num_images=10):
        """
        Capture multiple face images for a person
        
        Args:
            person_name (str): Name of the person
            camera_index (int): Camera index to use
            num_images (int): Number of images to capture
            
        Returns:
            int: Number of images successfully saved
        """
        # Create directory for this person
        person_dir = self.output_dir / person_name
        person_dir.mkdir(parents=True, exist_ok=True)
        
        existing_images = len(list(person_dir.glob('*.jpg')))
        
        print(f"\n{'='*60}")
        print(f"📸 Capturing faces for: {person_name}")
        print(f"{'='*60}")
        print(f"Directory: {person_dir}")
        print(f"Existing images: {existing_images}")
        print(f"Target: {num_images} new images")
        print("\nInstructions:")
        print("  • Face the camera")
        print("  • Change angle/lighting for better training data")
        print("  • Press SPACE to capture")
        print("  • Press 'q' to stop")
        print("  • Press 'c' to clear last image")
        print(f"{'='*60}\n")
        
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            print(f"❌ Cannot open camera {camera_index}")
            return 0
        
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        captured_count = 0
        total_saved = existing_images
        
        try:
            while captured_count < num_images:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Failed to read frame from camera")
                    break
                
                # Detect faces
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_detector.detectMultiScale(
                    gray, 1.1, 5, minSize=(50, 50)
                )
                
                # Draw rectangles and info
                display_frame = frame.copy()
                
                if len(faces) > 0:
                    for (x, y, w, h) in faces:
                        cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(display_frame, 'Face detected', (x, y-10),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                else:
                    cv2.putText(display_frame, 'No face detected', (20, 40),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                
                # Add status
                status_text = f"Captured: {captured_count}/{num_images}"
                cv2.putText(display_frame, status_text, (20, 80),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.putText(display_frame, "[SPACE] Capture  [q] Quit  [c] Clear last", (10, 470),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                cv2.imshow(f'Capture Faces - {person_name}', display_frame)
                
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord(' '):  # Space to capture
                    if len(faces) > 0:
                        # Save the largest face
                        largest_face = max(faces, key=lambda f: f[2]*f[3])
                        x, y, w, h = largest_face
                        
                        face_region = frame[y:y+h, x:x+w]
                        
                        # Generate filename with timestamp
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"{person_name}_{total_saved:03d}_{timestamp}.jpg"
                        filepath = person_dir / filename
                        
                        # Save the face
                        cv2.imwrite(str(filepath), face_region)
                        captured_count += 1
                        total_saved += 1
                        
                        print(f"✓ Captured {captured_count}/{num_images}: {filename}")
                    else:
                        print("⚠️  No face detected in current frame")
                
                elif key == ord('q'):  # q to quit
                    print(f"\n⚠️  Stopped early. Captured {captured_count}/{num_images} images")
                    break
                
                elif key == ord('c'):  # c to clear
                    if captured_count > 0:
                        # Find and delete the last image
                        images = sorted(list(person_dir.glob('*.jpg')))
                        if images:
                            last_image = images[-1]
                            os.remove(str(last_image))
                            captured_count -= 1
                            total_saved -= 1
                            print(f"🗑️  Removed last image. Captured: {captured_count}/{num_images}")
        
        except KeyboardInterrupt:
            print(f"\n⚠️  Interrupted by user. Captured {captured_count}/{num_images} images")
        finally:
            cap.release()
            cv2.destroyAllWindows()
        
        print(f"\n{'='*60}")
        print(f"✓ Capture complete for {person_name}")
        print(f"Total images saved: {total_saved}")
        print(f"Location: {person_dir}")
        print(f"{'='*60}\n")
        
        return captured_count
    
    def batch_capture(self, names, camera_index=0, images_per_person=10):
        """
        Capture faces for multiple people
        
        Args:
            names (list): List of person names
            camera_index (int): Camera index to use
            images_per_person (int): Images to capture per person
            
        Returns:
            dict: Statistics of captured images
        """
        stats = {}
        
        for i, name in enumerate(names, 1):
            print(f"\n\n📍 Processing person {i}/{len(names)}")
            count = self.capture_faces_for_person(name, camera_index, images_per_person)
            stats[name] = count
            
            if i < len(names):
                print(f"Next: {names[i]}")
                input("Press ENTER when ready for next person...")
        
        return stats
    
    def list_captured_faces(self):
        """
        List all captured faces organized by person
        
        Returns:
            dict: Dictionary with person names and image counts
        """
        people = {}
        
        if not self.output_dir.exists():
            return people
        
        for person_dir in self.output_dir.iterdir():
            if person_dir.is_dir():
                images = list(person_dir.glob('*.jpg')) + list(person_dir.glob('*.png'))
                people[person_dir.name] = {
                    'count': len(images),
                    'path': str(person_dir),
                    'images': [str(img.name) for img in images]
                }
        
        return people
    
    def display_captured_summary(self):
        """Display summary of all captured faces"""
        people = self.list_captured_faces()
        
        if not people:
            print(f"\n❌ No captured faces found in {self.output_dir}\n")
            return
        
        print(f"\n{'='*60}")
        print("📊 CAPTURED FACES SUMMARY")
        print(f"{'='*60}")
        print(f"Location: {self.output_dir}")
        print(f"Total people: {len(people)}\n")
        
        total_images = 0
        for name, data in sorted(people.items()):
            count = data['count']
            total_images += count
            status = "✓" if count >= 10 else "⚠"
            print(f"{status} {name:<20} {count:3d} images")
        
        print(f"{'─'*60}")
        print(f"{'TOTAL':<20} {total_images:3d} images")
        print(f"{'='*60}\n")
        
        return people
