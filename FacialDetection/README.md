# Facial Recognition Application

A comprehensive Python application for facial detection and recognition using computer vision techniques.

## 🚀 Quick Start (5 Minutes)

### For Complete Beginners - Interactive Wizard

```bash
# Activate environment
source .venv/bin/activate

# Run the guided wizard
python capture_wizard.py
```

The wizard will guide you through:
1. ✓ Capturing faces for each person (15 images per person)
2. ✓ Viewing your captured dataset
3. ✓ Training the recognition model
4. ✓ Testing the system

### For Advanced Users - Command Line

```bash
# 1. Capture faces (do this for each person)
python src/main.py --mode capture --name "Person1" --count 15
python src/main.py --mode capture --name "Person2" --count 15

# 2. View what you captured
python src/main.py --list

# 3. Train the model
python src/main.py --mode train --dataset data/train/

# 4. Test with live camera
python src/main.py --mode video --camera 0
```

## Features
- **Face Detection**: Detect faces in images and video streams
- **Face Recognition**: Identify and recognize faces against a trained database
- **Face Comparison**: Compare faces and calculate similarity scores
- **Real-time Processing**: Process video feeds in real-time

## Project Structure
```
FacialDetection/
├── src/                    # Main application source code
│   ├── __init__.py
│   ├── main.py            # Entry point
│   ├── face_detector.py    # Face detection module
│   ├── face_recognizer.py  # Face recognition module
│   ├── face_encoder.py     # Face encoding module
│   └── utils.py           # Utility functions
├── models/                # Trained models and encodings
│   └── known_faces.pkl    # Stored face encodings
├── data/                  # Training and test data
│   ├── train/            # Training images
│   └── test/             # Test images
├── tests/                 # Unit tests
│   └── test_detector.py
├── config/                # Configuration files
│   └── config.yaml
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md             # This file
```

## Camera Access on macOS

### ⚠️ Important: Grant Camera Permissions

Before using the video mode, you must grant camera access to your Terminal or Python environment.

#### Option 1: Automatic Setup (Recommended)
```bash
./setup_camera.sh
```
This script will guide you through the process and test your camera.

#### Option 2: Manual Setup

1. **Enable Camera Access for Terminal**
   - Open **System Settings**
   - Go to **Privacy & Security** → **Camera**
   - Click the **+** button and add **Terminal**
   - Restart the terminal

2. **Optional: Enable Full Disk Access** (if camera still doesn't work)
   - Open **System Settings**
   - Go to **Privacy & Security** → **Full Disk Access**
   - Click **+** and add **Terminal**
   - Restart the terminal

3. **Test Camera Access**
   ```bash
   source .venv/bin/activate
   python src/camera_utils.py
   ```
   This will:
   - Detect available cameras
   - Display camera properties
   - Test live video stream for 5 seconds

### Running with Camera

```bash
# Start with default camera (usually built-in)
python src/main.py --mode video --camera 0

# Use external camera if connected
python src/main.py --mode video --camera 1

# Adjust detection sensitivity
python src/main.py --mode video --camera 0 --threshold 0.5
```

### Camera Utilities

**Check available cameras:**
```python
from src.camera_utils import list_available_cameras, print_camera_diagnostics

# List camera indices
cameras = list_available_cameras()
print(cameras)

# Print diagnostics
print_camera_diagnostics()
```

### Troubleshooting Camera Issues

#### "OpenCV: not authorized to capture video"
- Grant camera access in System Settings > Privacy & Security > Camera
- Make sure Terminal is in the list

#### "Cannot open camera" error
1. Check Settings > Privacy & Security > Camera
2. Verify camera access is enabled
3. Close other apps using the camera (FaceTime, Zoom, etc.)
4. Try a different camera index: `--camera 1`, `--camera 2`, etc.
5. Restart the application

#### No cameras detected
- Run `python src/camera_utils.py` for full diagnostics
- Enable Full Disk Access for Terminal in System Settings
- Check System Report > System Information for camera hardware



### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup
1. Clone or extract the project:
   ```
   cd FacialDetection
   ```

2. Create a virtual environment:
   ```
   python3 -m venv venv
   ```

3. Activate the virtual environment:
   - **macOS/Linux**:
     ```
     source venv/bin/activate
     ```
   - **Windows**:
     ```
     venv\Scripts\activate
     ```

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

### Detect Faces in an Image
```python
from src.face_detector import FaceDetector

detector = FaceDetector()
faces, image = detector.detect_faces('path/to/image.jpg')
```

### Capture Faces from Camera (Training Data)

This is the recommended workflow to build your training dataset.

#### 1. Capture Faces for Each Person

Capture 10-15 images per person from different angles, lighting, and distances:

```bash
# Capture for first person
python src/main.py --mode capture --name "John Doe" --count 15

# Capture for second person
python src/main.py --mode capture --name "Jane Smith" --count 15

# Capture for more people
python src/main.py --mode capture --name "Bob Johnson" --count 15
```

**During capture:**
- **SPACE** - Capture the current frame
- **q** - Stop capturing
- **c** - Delete last captured image
- Face the camera at different angles for better training

Images are saved to `data/train/[Name]/` automatically.

#### 2. View Captured Faces

```bash
python src/main.py --list
```

Shows summary of all captured faces:
```
========================================================
📊 CAPTURED FACES SUMMARY
========================================================
Location: data/train
Total people: 3

✓ John Doe               15 images
✓ Jane Smith             15 images
✓ Bob Johnson            10 images
────────────────────────────────────────────────────────
TOTAL                    40 images
========================================================
```

#### 3. Train the Model

```bash
python src/main.py --mode train --dataset data/train/
```

Output:
```
Training on dataset: data/train
  Processing John Doe...
  Processing Jane Smith...
  Processing Bob Johnson...
Training complete! Encoded 40 faces
```

#### 4. Test Recognition

Test on a single image:
```bash
python src/main.py --mode recognize --image path/to/test.jpg
```

Or use live video:
```bash
python src/main.py --mode video --camera 0
```

### Recognize Faces
```python
from src.face_recognizer import FaceRecognizer

recognizer = FaceRecognizer()
recognizer.train_on_directory('data/train/')
results = recognizer.recognize_faces('path/to/image.jpg')
```

### Compare Faces
```python
from src.face_encoder import FaceEncoder

encoder = FaceEncoder()
similarity = encoder.compare_faces('image1.jpg', 'image2.jpg')
```

## 📸 Detailed Capture Workflow

### What is Capture Mode?

The capture mode lets you collect training data by recording face images from your camera and associating them with names. This data is then used to train the facial recognition model.

### Why Multiple Images?

- **10-15 images per person** gives good results
- **Different angles**: Front, left, right
- **Different lighting**: Bright, dim, side-lit
- **Different distances**: Close and farther away
- More data = Better accuracy

### Step-by-Step Capture

#### Option A: Interactive Wizard (Recommended for Beginners)

```bash
source .venv/bin/activate
python capture_wizard.py

# Menu will appear:
# 1. Add new person (capture faces)
# 2. View captured faces
# 3. Train model
# 4. Exit
```

#### Option B: Command Line (Faster)

```bash
source .venv/bin/activate

# Capture 10 images
python src/main.py --mode capture --name "Alice Johnson" --count 10

# Capture with custom camera
python src/main.py --mode capture --name "Bob Smith" --count 15 --camera 1

# View all captured faces
python src/main.py --list
```

#### Option C: Python Script

```python
from src.face_capture import FaceCapture

# Initialize
capture = FaceCapture(output_dir='data/train')

# Capture for Alice
capture.capture_faces_for_person("Alice Johnson", camera_index=0, num_images=15)

# Capture for Bob
capture.capture_faces_for_person("Bob Smith", camera_index=0, num_images=15)

# View summary
capture.display_captured_summary()

# List all people
people = capture.list_captured_faces()
for name, info in people.items():
    print(f"{name}: {info['count']} images")
```

### Capture Controls

During capture, you'll see a window with your camera feed:

| Key | Action |
|-----|--------|
| **SPACE** | Capture current frame |
| **q** | Stop capturing |
| **c** | Delete last captured image |
| **ESC** | Quit |

### File Organization

Your captured faces are automatically organized:

```
data/train/
├── Alice Johnson/
│   ├── Alice Johnson_000_20260219_153045.jpg
│   ├── Alice Johnson_001_20260219_153102.jpg
│   └── ... (15 total)
├── Bob Smith/
│   ├── Bob Smith_000_20260219_153120.jpg
│   └── ... (10 total)
└── Carol White/
    └── ... (12 total)
```

### Training the Model

After capturing, train the model once:

```bash
python src/main.py --mode train --dataset data/train/

# Output:
# Training on dataset: data/train
#   Processing Alice Johnson...
#   Processing Bob Smith...
#   Processing Carol White...
# Training complete! Encoded 40 faces
```

The trained model is saved to `models/known_faces.pkl`

### Testing Recognition

#### Single Image Test

```bash
python src/main.py --mode recognize --image test_photo.jpg

# Output:
# Found 1 face(s)
# Recognition results:
#   1. Alice Johnson (confidence: 0.92)
```

#### Live Camera Test

```bash
python src/main.py --mode video --camera 0

# Shows real-time recognition with:
# - Face detection boxes
# - Names and confidence scores
# - Frame info overlay
# - Press 'q' to quit
```

### Troubleshooting Capture

#### "No faces detected"
- Make sure your face is clearly visible
- Ensure good lighting
- Try moving closer to the camera
- Adjust camera angle

#### "Cannot save images"
- Check that `data/train/` directory exists
- Verify write permissions
- Try creating the directory manually: `mkdir -p data/train/John`

#### Camera not working
- Run diagnostics: `python src/camera_utils.py`
- Check System Settings > Privacy & Security > Camera
- Verify camera access is enabled

## Key Modules

### face_detector.py
Handles face detection using OpenCV's pre-trained Haar Cascade classifiers or deep learning models.

### face_recognizer.py
Performs face recognition by comparing face encodings against a trained database.

### face_encoder.py
Converts facial images into numerical encodings for comparison.

### utils.py
Provides utility functions for image processing and file handling.

## Configuration
Edit `config/config.yaml` to customize:
- Detection sensitivity
- Recognition confidence threshold
- Model paths
- Input/output directories

## Dependencies
- **opencv-python**: Computer vision library
- **face-recognition**: Face recognition API
- **numpy**: Numerical computing
- **Pillow**: Image processing
- **scikit-learn**: Machine learning utilities
- **matplotlib**: Visualization

## Example Workflow

### Building a Custom Facial Recognition Dataset

```bash
# 1. Activate virtual environment
source .venv/bin/activate

# 2. Capture training images for multiple people
python src/main.py --mode capture --name "Alice Johnson" --count 15 --camera 0
python src/main.py --mode capture --name "Bob Smith" --count 15 --camera 0
python src/main.py --mode capture --name "Carol White" --count 15 --camera 0

# 3. View your captured dataset
python src/main.py --list

# 4. Train the model (one-time setup)
python src/main.py --mode train --dataset data/train/

# 5. Test on single images
python src/main.py --mode detect --image test_image.jpg
python src/main.py --mode recognize --image test_image.jpg

# 6. Use live camera for real-time recognition
python src/main.py --mode video --camera 0
```

### Complete Python Example

```python
import cv2
from src.face_capture import FaceCapture
from src.face_detector import FaceDetector
from src.face_recognizer import FaceRecognizer

# Step 1: Capture training faces
capture = FaceCapture(output_dir='data/train')
capture.capture_faces_for_person("Alice", camera_index=0, num_images=15)
capture.capture_faces_for_person("Bob", camera_index=0, num_images=15)

# View what was captured
capture.display_captured_summary()

# Step 2: Train on the captured data
recognizer = FaceRecognizer()
recognizer.train_on_directory('data/train/')

# Step 3: Test recognition
detector = FaceDetector()
faces, image_with_boxes = detector.detect_faces('test_image.jpg')

for i, face in enumerate(faces):
    x, y, w, h = face
    print(f"Face {i+1}: ({x}, {y}, {w}x{h})")

# Step 4: Recognize in video
recognizer.recognize_faces('test_image.jpg')

# Step 5: Compare two faces
from src.face_encoder import FaceEncoder
encoder = FaceEncoder()
are_same, similarity = encoder.compare_faces('alice1.jpg', 'alice2.jpg')
print(f"Same person: {are_same}, Similarity: {similarity:.2f}")
```

## Performance Tips
- Resize images to reasonable dimensions for faster processing
- Use GPU acceleration if available
- Batch process multiple images for efficiency
- Cache face encodings to avoid redundant calculations

## Troubleshooting
- **Face not detected**: Ensure image quality and lighting
- **Recognition failing**: Train with more faces or adjust confidence threshold
- **Performance issues**: Reduce image resolution or use GPU acceleration

## License
This project is provided as-is for educational purposes.

## Support
For issues or questions, refer to the documentation in individual modules or revise the code structure as needed.
