# Facial Recognition Application

This is a Python-based facial recognition application that uses OpenCV and template matching for face detection and recognition.

## Project Structure
- `src/` - Main application source code
- `models/` - Trained models and face encodings
- `data/` - Training and test images
- `tests/` - Unit tests
- `config/` - Configuration files

## Development Setup
1. Create a Python virtual environment: `python3 -m venv venv`
2. Activate it: `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`

## macOS Camera Access Setup ⚠️
Before using video mode, grant camera permissions:
```bash
# Automatic setup
./setup_camera.sh

# Or manually:
# System Settings > Privacy & Security > Camera > Add Terminal
```

Then test camera access:
```bash
python src/camera_utils.py
```

## Running the Application
- Face detection: `python src/main.py --mode detect --image path/to/image.jpg`
- Face recognition: `python src/main.py --mode recognize --image path/to/image.jpg`
- Train model: `python src/main.py --mode train --dataset data/train/`
- Video mode: `python src/main.py --mode video --camera 0`

## Key Dependencies
- OpenCV (cv2) - Computer vision
- NumPy - Numerical computing
- Pillow - Image processing
- scikit-learn - Machine learning utilities
- matplotlib - Visualization
- scipy - Scientific computing

## Technology Stack
- **Face Detection**: OpenCV Haar Cascades
- **Face Recognition**: Template matching with CV2
- **Image Processing**: NumPy and OpenCV

## Camera Requirements
- macOS: Grant camera access in System Settings
- Camera index: 0 (built-in), 1+ (external cameras)

