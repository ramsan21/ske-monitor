"""
Face Encoder Module
Handles face detection and comparison using template matching
"""

import cv2
import numpy as np


class FaceEncoder:
    """Encodes and compares facial features"""
    
    def __init__(self):
        """Initialize the FaceEncoder"""
        self.face_detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def encode_face(self, image_path):
        """
        Encode a face image into a template
        
        Args:
            image_path (str): Path to image file
            
        Returns:
            np.ndarray: Face template (100x100 grayscale image)
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
        
        if len(faces) == 0:
            raise ValueError(f"No face found in image: {image_path}")
        
        x, y, w, h = faces[0]
        face_region = gray[y:y+h, x:x+w]
        face_resized = cv2.resize(face_region, (100, 100))
        
        return face_resized
    
    def encode_faces(self, image_path):
        """
        Encode all faces in an image
        
        Args:
            image_path (str): Path to image file
            
        Returns:
            List[np.ndarray]: List of face templates
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
        
        face_templates = []
        for x, y, w, h in faces:
            face_region = gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_region, (100, 100))
            face_templates.append(face_resized)
        
        return face_templates
    
    def compare_encodings(self, template1, template2):
        """
        Compare two face templates
        
        Args:
            template1 (np.ndarray): First face template
            template2 (np.ndarray): Second face template
            
        Returns:
            float: Similarity score (0-1, higher is more similar)
        """
        # Ensure same size
        if template1.shape != template2.shape:
            template2 = cv2.resize(template2, (template1.shape[1], template1.shape[0]))
        
        # Calculate mean squared error
        mse = np.mean((template1.astype(float) - template2.astype(float)) ** 2)
        
        # Convert MSE to similarity score
        similarity = 1.0 / (1.0 + mse / 1000)
        
        return max(0.0, min(1.0, similarity))
    
    def compare_faces(self, image_path1, image_path2):
        """
        Compare two face images
        
        Args:
            image_path1 (str): Path to first image
            image_path2 (str): Path to second image
            
        Returns:
            Tuple[bool, float]: (are_same_person, similarity_score)
        """
        try:
            template1 = self.encode_face(image_path1)
            template2 = self.encode_face(image_path2)
            
            similarity = self.compare_encodings(template1, template2)
            are_same = similarity > 0.6
            
            return are_same, similarity
        except ValueError as e:
            print(f"Error: {e}")
            return False, 0.0
    
    def find_best_match(self, unknown_template, known_templates, known_names):
        """
        Find the best match for an unknown face
        
        Args:
            unknown_template (np.ndarray): Unknown face template
            known_templates (List[np.ndarray]): Known face templates
            known_names (List[str]): Names corresponding to known templates
            
        Returns:
            Tuple[str, float]: (matched_name, confidence)
        """
        if not known_templates:
            return "Unknown", 0.0
        
        best_match_name = "Unknown"
        best_similarity = 0.0
        
        for template, name in zip(known_templates, known_names):
            similarity = self.compare_encodings(unknown_template, template)
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match_name = name
        
        if best_similarity > 0.6:
            return best_match_name, best_similarity
        else:
            return "Unknown", 0.0
