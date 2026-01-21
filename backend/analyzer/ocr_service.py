import pytesseract
from PIL import Image
import os

if os.name == 'nt':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text_from_image(image_path):
    """
    Extract text from image using Tesseract OCR
    """
    try:
        image = Image.open(image_path)
    
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        extracted_text = pytesseract.image_to_string(image, lang='eng')
        
        return extracted_text.strip()
    
    except Exception as e:
        print(f"OCR Error: {str(e)}")
        return f"Error extracting text: {str(e)}"