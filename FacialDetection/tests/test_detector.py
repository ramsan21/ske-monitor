"""
Unit Tests for Facial Detection
"""

import unittest
import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from face_detector import FaceDetector


class TestFaceDetector(unittest.TestCase):
    """Test cases for FaceDetector"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        cls.detector = FaceDetector()
    
    def test_detector_initialization(self):
        """Test that detector initializes correctly"""
        self.assertIsNotNone(self.detector)
        self.assertIsNotNone(self.detector.face_cascade)
    
    def test_invalid_image_path(self):
        """Test handling of invalid image path"""
        with self.assertRaises(ValueError):
            self.detector.detect_faces('nonexistent_image.jpg')
    
    def test_cascade_classifier_loaded(self):
        """Test that Haar Cascade classifier is properly loaded"""
        self.assertFalse(self.detector.face_cascade.empty())


if __name__ == '__main__':
    unittest.main()
