from PIL import Image
import pytesseract
import io

def ocr_image_bytes(image_bytes):
    """Return text extracted from an image byte string"""
    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    text = pytesseract.image_to_string(image)
    return text
