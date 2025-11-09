"""
YOLO-based Halal Logo Detector
Uses YOLO model to detect halal certification logos in product images
"""
import os
from pathlib import Path
from PIL import Image
import numpy as np

# Global variable to store loaded model
_yolo_model = None

def get_model_path():
    """Get the path to the YOLO model file"""
    base_dir = Path(__file__).resolve().parent.parent.parent
    possible_paths = [
        base_dir / 'best.pt',
        Path('/home/dev/Documents/CV_Assignment_2/best.pt'),
        Path.cwd() / 'best.pt',
    ]
    
    for path in possible_paths:
        if path.exists():
            return str(path)
    
    raise FileNotFoundError(
        f"YOLO model file (best.pt) not found. Checked locations: {[str(p) for p in possible_paths]}"
    )

def load_yolo_model():
    """Load YOLO model (singleton pattern)"""
    global _yolo_model
    
    if _yolo_model is None:
        try:
            from ultralytics import YOLO
            
            model_path = get_model_path()
            print(f"Loading YOLO model from: {model_path}")
            
            _yolo_model = YOLO(model_path)
            print("YOLO model loaded successfully!")
            
        except ImportError:
            raise ImportError(
                "ultralytics package not installed. Install it with: pip install ultralytics"
            )
        except Exception as e:
            raise Exception(f"Failed to load YOLO model: {str(e)}")
    
    return _yolo_model

def detect_halal_logo(image_file, confidence_threshold=0.25):
    """
    Detect halal logo in an image using YOLO model
    
    Args:
        image_file: Django uploaded file or file path
        confidence_threshold: Minimum confidence for detection (default 0.25)
        
    Returns:
        dict with:
            - detected: bool (True if logo found)
            - confidence: float (max confidence if detected)
            - logo_count: int (number of logos detected)
            - boxes: list of bounding boxes
            - logo_type: str (detected logo class if any)
    """
    try:
        # Load model
        model = load_yolo_model()
        
        # Load image
        if hasattr(image_file, 'read'):
            # Django uploaded file
            from io import BytesIO
            image = Image.open(BytesIO(image_file.read()))
            # Reset file pointer
            image_file.seek(0)
        else:
            # File path
            image = Image.open(image_file)
        
        # Convert PIL to numpy array
        img_array = np.array(image)
        
        # Run YOLO detection
        results = model(img_array, conf=confidence_threshold, verbose=False)
        
        # Process results
        detections = []
        max_confidence = 0.0
        logo_type = None
        
        for result in results:
            boxes = result.boxes
            if boxes is not None and len(boxes) > 0:
                for box in boxes:
                    # Get box data
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = model.names[class_id] if hasattr(model, 'names') else f"class_{class_id}"
                    
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    detections.append({
                        'confidence': confidence,
                        'class_id': class_id,
                        'class_name': class_name,
                        'bbox': [float(x1), float(y1), float(x2), float(y2)]
                    })
                    
                    if confidence > max_confidence:
                        max_confidence = confidence
                        logo_type = class_name
        
        # Determine if halal logo was detected
        detected = len(detections) > 0
        
        return {
            'detected': detected,
            'confidence': max_confidence if detected else 0.0,
            'logo_count': len(detections),
            'boxes': detections,
            'logo_type': logo_type if detected else None
        }
        
    except Exception as e:
        print(f"Error in logo detection: {str(e)}")
        raise Exception(f"Logo detection failed: {str(e)}")

