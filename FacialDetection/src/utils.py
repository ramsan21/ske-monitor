"""
Utility Functions Module
Provides helper functions for image processing and file operations
"""

import os
import cv2
import numpy as np
from pathlib import Path


def load_image(image_path):
    """
    Load an image from file
    
    Args:
        image_path (str): Path to image file
        
    Returns:
        np.ndarray: Image array in BGR format
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Failed to load image: {image_path}")
    return image


def save_image(image, output_path):
    """
    Save an image to file
    
    Args:
        image (np.ndarray): Image array
        output_path (str): Path for output file
    """
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_path, image)


def resize_image(image, width=None, height=None, maintain_aspect=True):
    """
    Resize an image
    
    Args:
        image (np.ndarray): Image array
        width (int): Target width
        height (int): Target height
        maintain_aspect (bool): Whether to maintain aspect ratio
        
    Returns:
        np.ndarray: Resized image
    """
    h, w = image.shape[:2]
    
    if maintain_aspect:
        if width is not None and height is None:
            ratio = width / w
            height = int(h * ratio)
        elif height is not None and width is None:
            ratio = height / h
            width = int(w * ratio)
    
    if width and height:
        return cv2.resize(image, (width, height))
    return image


def convert_color(image, target_color):
    """
    Convert image color space
    
    Args:
        image (np.ndarray): Image array
        target_color (str): 'gray', 'rgb', 'hsv'
        
    Returns:
        np.ndarray: Converted image
    """
    if target_color == 'gray':
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    elif target_color == 'rgb':
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    elif target_color == 'hsv':
        return cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    return image


def get_image_files(directory, extensions=('.jpg', '.jpeg', '.png')):
    """
    Get all image files in a directory
    
    Args:
        directory (str): Directory path
        extensions (tuple): File extensions to look for
        
    Returns:
        List[str]: List of image file paths
    """
    image_files = []
    for ext in extensions:
        image_files.extend(Path(directory).glob(f'**/*{ext}'))
        image_files.extend(Path(directory).glob(f'**/*{ext.upper()}'))
    
    return sorted([str(f) for f in image_files])


def draw_rectangle(image, x, y, width, height, color=(0, 255, 0), thickness=2, label=None):
    """
    Draw a rectangle on an image
    
    Args:
        image (np.ndarray): Image array
        x (int): X coordinate
        y (int): Y coordinate
        width (int): Rectangle width
        height (int): Rectangle height
        color (tuple): BGR color
        thickness (int): Line thickness
        label (str): Optional label text
        
    Returns:
        np.ndarray: Image with rectangle
    """
    result = image.copy()
    cv2.rectangle(result, (x, y), (x + width, y + height), color, thickness)
    
    if label:
        cv2.putText(result, label, (x, y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    
    return result


def display_image(image, window_name='Image', width=800):
    """
    Display an image in a window
    
    Args:
        image (np.ndarray): Image array
        window_name (str): Window title
        width (int): Window width
    """
    resized = resize_image(image, width=width)
    cv2.imshow(window_name, resized)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
