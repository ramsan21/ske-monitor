"""
Face Recognition Module
Handles face recognition using face detection and template matching
"""

import os
import pickle
import numpy as np
from pathlib import Path
from collections import defaultdict
import cv2


class FaceRecognizer:
    """Recognizes faces using face detection and template matching"""
    
    def __init__(self, threshold=0.6, encodings_file='models/known_faces.pkl'):
        """
        Initialize the FaceRecognizer
        
        Args:
            threshold (float): Distance threshold for face matching
            encodings_file (str): Path to save/load face encodings
        """
        self.threshold = threshold
        self.encodings_file = encodings_file
        self.known_templates = []
        self.known_names = []
        self.face_detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        Path(encodings_file).parent.mkdir(parents=True, exist_ok=True)
        self._load_encodings()
    
    def train_on_directory(self, dataset_path):
        """
        Train on a directory of labeled face images
        
        Args:
            dataset_path (str): Path to directory with subdirectories named after people
        """
        dataset_path = Path(dataset_path)
        self.known_templates = []
        self.known_names = []
        
        print(f"Training on dataset: {dataset_path}")
        
        for person_dir in dataset_path.iterdir():
            if not person_dir.is_dir():
                continue
            
            person_name = person_dir.name
            print(f"  Processing {person_name}...")
            
            for image_file in list(person_dir.glob('*.jpg')) + list(person_dir.glob('*.png')):
                try:
                    image = cv2.imread(str(image_file))
                    if image is None:
                        continue
                    
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
                    
                    for (x, y, w, h) in faces:
                        face_region = gray[y:y+h, x:x+w]
                        # Resize to standard size for comparison
                        face_resized = cv2.resize(face_region, (100, 100))
                        self.known_templates.append(face_resized)
                        self.known_names.append(person_name)
                except Exception as e:
                    print(f"    Error processing {image_file.name}: {e}")
        
        self._save_encodings()
        print(f"Training complete! Encoded {len(self.known_templates)} faces")
    
    def recognize_faces(self, image_path):
        """
        Recognize faces in an image
        
        Args:
            image_path (str): Path to image file
            
        Returns:
            List[Tuple[str, float]]: List of (name, confidence) tuples
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
        
        results = []
        
        if len(self.known_templates) == 0:
            return [("Unknown", 0.0) for _ in faces]
        
        for (x, y, w, h) in faces:
            face_region = gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_region, (100, 100))
            
            # Compare with known faces using correlation
            best_match_name = "Unknown"
            best_confidence = 0.0
            
            for template, name in zip(self.known_templates, self.known_names):
                # Use template matching
                result = cv2.matchTemplate(face_resized, template, cv2.TM_CCOEFF)
                similarity = result[0][0]
                
                # Normalize similarity to 0-1 range
                confidence = max(0, min(1, (similarity + 10000) / 20000))
                
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match_name = name
            
            if best_confidence > self.threshold:
                results.append((best_match_name, best_confidence))
            else:
                results.append(("Unknown", 0.0))
        
        return results
    
    def compare_faces(self, image_path1, image_path2):
        """
        Compare two face images
        
        Args:
            image_path1 (str): Path to first image
            image_path2 (str): Path to second image
            
        Returns:
            float: Similarity score (0-1, higher is more similar)
        """
        img1 = cv2.imread(image_path1)
        img2 = cv2.imread(image_path2)
        
        if img1 is None or img2 is None:
            return 0.0
        
        gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
        
        # Resize both to same size
        face1_resized = cv2.resize(gray1, (100, 100))
        face2_resized = cv2.resize(gray2, (100, 100))
        
        # Calculate mean squared error
        mse = np.mean((face1_resized.astype(float) - face2_resized.astype(float)) ** 2)
        
        # Convert MSE to similarity score (0-1)
        similarity = 1.0 / (1.0 + mse / 1000)
        
        return max(0.0, min(1.0, similarity))
    
    def _load_encodings(self):
        """Load saved face templates from file"""
        if Path(self.encodings_file).exists():
            try:
                with open(self.encodings_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_templates = data.get('templates', [])
                    self.known_names = data.get('names', [])
                    print(f"Loaded {len(self.known_templates)} face templates")
            except Exception as e:
                print(f"Error loading encodings: {e}")
    
    def _save_encodings(self):
        """Save face templates to file"""
        data = {
            'templates': self.known_templates,
            'names': self.known_names
        }
        with open(self.encodings_file, 'wb') as f:
            pickle.dump(data, f)
