"""
Model loader for Halal/Haram ingredient classifier
Loads the trained model and vectorizer once and reuses them
"""
import os
import pickle
import re
from pathlib import Path

# Global variables to store loaded model and vectorizer
_model = None
_vectorizer = None

def get_model_path():
    """Get the path to the model file"""
    # Try multiple possible locations
    base_dir = Path(__file__).resolve().parent.parent.parent
    possible_paths = [
        base_dir / 'models' / 'halal_model_new.pkl',
        base_dir / 'halal_model_new.pkl',
        Path('/home/dev/Documents/CV_Assignment_2/backend/models/halal_model_new.pkl'),
        Path('/home/dev/Documents/CV_Assignment_2/models/halal_model_new.pkl'),
        Path('/home/dev/Documents/CV_Assignment_2/halal_model_new.pkl'),
        Path.cwd() / 'models' / 'halal_model_new.pkl',
        Path.cwd() / 'halal_model_new.pkl',
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    
    # List available paths for debugging
    available_dirs = [str(p) for p in possible_paths[:3] if p.parent.exists()]
    error_msg = (
        f"Model file not found. Please ensure halal_model_new.pkl is available.\n"
        f"Checked locations: {[str(p) for p in possible_paths]}\n"
        f"Available directories: {available_dirs}"
    )
    raise FileNotFoundError(error_msg)

def get_vectorizer_path():
    """Get the path to the vectorizer file"""
    base_dir = Path(__file__).resolve().parent.parent.parent
    possible_paths = [
        base_dir / 'models' / 'vectorizer_new.pkl',
        base_dir / 'vectorizer_new.pkl',
        Path('/home/dev/Documents/CV_Assignment_2/backend/models/vectorizer_new.pkl'),
        Path('/home/dev/Documents/CV_Assignment_2/models/vectorizer_new.pkl'),
        Path('/home/dev/Documents/CV_Assignment_2/vectorizer_new.pkl'),
        Path.cwd() / 'models' / 'vectorizer_new.pkl',
        Path.cwd() / 'vectorizer_new.pkl',
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    
    # List available paths for debugging
    available_dirs = [str(p) for p in possible_paths[:3] if p.parent.exists()]
    error_msg = (
        f"Vectorizer file not found. Please ensure vectorizer_new.pkl is available.\n"
        f"Checked locations: {[str(p) for p in possible_paths]}\n"
        f"Available directories: {available_dirs}"
    )
    raise FileNotFoundError(error_msg)

def load_model():
    """Load the model and vectorizer (singleton pattern)"""
    global _model, _vectorizer
    
    if _model is None or _vectorizer is None:
        try:
            model_path = get_model_path()
            vectorizer_path = get_vectorizer_path()
            
            print(f"Loading model from: {model_path}")
            with open(model_path, 'rb') as f:
                _model = pickle.load(f)
            
            print(f"Loading vectorizer from: {vectorizer_path}")
            with open(vectorizer_path, 'rb') as f:
                _vectorizer = pickle.load(f)
            
            print("Model and vectorizer loaded successfully!")
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            raise
    
    return _model, _vectorizer

def preprocess_text(text):
    """Clean and preprocess ingredient text (same as training)"""
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep spaces
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    
    return text.strip()

def predict_ingredient(text, model=None, vectorizer=None):
    """Predict if ingredient is halal or haram"""
    if model is None or vectorizer is None:
        model, vectorizer = load_model()
    
    # Preprocess the input text
    text_clean = preprocess_text(text)
    
    if not text_clean:
        return 'CHECK_REQUIRED', 0.0, {'halal': 0.5, 'haram': 0.5}
    
    # Transform using vectorizer
    text_vectorized = vectorizer.transform([text_clean])
    
    # Make prediction
    prediction = model.predict(text_vectorized)[0]
    probability = model.predict_proba(text_vectorized)[0]
    
    # Get class names
    classes = model.classes_
    prob_dict = {classes[i]: float(probability[i]) for i in range(len(classes))}
    
    # Get confidence
    confidence = float(max(probability))
    
    # Convert prediction to uppercase
    prediction_upper = prediction.upper()
    
    return prediction_upper, confidence, prob_dict

