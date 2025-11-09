"""
OCR utilities for extracting text from images
"""
import pytesseract
from PIL import Image
import io
import cv2
import numpy as np

def preprocess_image_for_ocr(image):
    """
    Preprocess image to improve OCR accuracy
    """
    # Convert PIL Image to numpy array
    if isinstance(image, Image.Image):
        img_array = np.array(image)
    else:
        img_array = image
    
    # Convert to grayscale if needed
    if len(img_array.shape) == 3:
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_array
    
    # Apply thresholding to get binary image
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
    
    # Convert back to PIL Image
    processed_image = Image.fromarray(denoised)
    
    return processed_image

def extract_text_from_image(image_file):
    """
    Extract text from uploaded image using OCR
    
    Args:
        image_file: Django uploaded file or file-like object
        
    Returns:
        str: Extracted text from image
    """
    try:
        # Read image
        if hasattr(image_file, 'read'):
            image = Image.open(io.BytesIO(image_file.read()))
        else:
            image = Image.open(image_file)
        
        # Preprocess image for better OCR
        processed_image = preprocess_image_for_ocr(image)
        
        # Extract text using Tesseract OCR
        # Use PSM mode 6 (Assume a single uniform block of text)
        # and OEM mode 3 (Default, based on what is available)
        custom_config = r'--oem 3 --psm 6'
        extracted_text = pytesseract.image_to_string(processed_image, config=custom_config)
        
        # Clean up extracted text
        extracted_text = extracted_text.strip()
        
        # If no text found, try with different PSM mode
        if not extracted_text or len(extracted_text) < 10:
            # Try PSM mode 11 (Sparse text. Find as much text as possible in no particular order)
            custom_config = r'--oem 3 --psm 11'
            extracted_text = pytesseract.image_to_string(processed_image, config=custom_config)
            extracted_text = extracted_text.strip()
        
        # If still no text, try original image without preprocessing
        if not extracted_text or len(extracted_text) < 10:
            extracted_text = pytesseract.image_to_string(image, config=custom_config)
            extracted_text = extracted_text.strip()
        
        return extracted_text
        
    except Exception as e:
        print(f"OCR Error: {str(e)}")
        raise Exception(f"Failed to extract text from image: {str(e)}")

