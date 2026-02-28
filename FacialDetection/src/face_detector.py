"""
Face Detection Module
Handles face detection using OpenCV and Haar Cascades
"""

import cv2
import numpy as np
from pathlib import Path


class FaceDetector:
    """Detects faces in images and video streams"""
    
    def __init__(self, cascade_file=None):
        """
        Initialize the FaceDetector
        
        Args:
            cascade_file (str): Path to Haar Cascade XML file.
                               Uses default if not provided.
        """
        if cascade_file is None:
            cascade_file = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        
        self.face_cascade = cv2.CascadeClassifier(cascade_file)
        if self.face_cascade.empty():
            raise ValueError(f"Failed to load cascade classifier: {cascade_file}")
    
    def detect_faces(self, image_path):
        """
        Detect faces in an image file
        
        Args:
            image_path (str): Path to the image file
            
        Returns:
            Tuple[List[Tuple[int, int, int, int]], np.ndarray]:
                - List of face rectangles (x, y, width, height)
                - Processed image with faces annotated
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        return self._detect_faces_in_image(image)
    
    def detect_faces_in_frame(self, frame):
        """
        Detect faces in a video frame
        
        Args:
            frame (np.ndarray): Video frame
            
        Returns:
            Tuple[List[Tuple[int, int, int, int]], np.ndarray]:
                - List of face rectangles (x, y, width, height)
                - Frame with faces annotated
        """
        return self._detect_faces_in_image(frame)
    
    def _detect_faces_in_image(self, image):
        """
        Internal method to detect faces in an image
        
        Args:
            image (np.ndarray): Image array
            
        Returns:
            Tuple: Face rectangles and annotated image
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            maxSize=(500, 500)
        )
        
        # Create annotated image
        annotated = image.copy()
        for (x, y, w, h) in faces:
            cv2.rectangle(annotated, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(annotated, 'Face', (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        return list(faces), annotated
    
    def extract_faces(self, image_path, padding=10):
        """
        Extract detected face regions from an image
        
        Args:
            image_path (str): Path to image file
            padding (int): Padding around face region
            
        Returns:
            List[np.ndarray]: List of extracted face images
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, 1.1, 5, minSize=(30, 30)
        )
        
        extracted_faces = []
        for (x, y, w, h) in faces:
            # Add padding
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(image.shape[1], x + w + padding)
            y2 = min(image.shape[0], y + h + padding)
            
            face_region = image[y1:y2, x1:x2]
            extracted_faces.append(face_region)
        
        return extracted_faces
