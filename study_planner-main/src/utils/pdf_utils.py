import fitz
import io
from PIL import Image

def extract_text_from_pdf_bytes(pdf_bytes):
    """Extract text from PDF bytes using PyMuPDF"""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    full_text = ""
    for page in doc:
        full_text += page.get_text("text") + "\n"
    doc.close()
    return full_text

def extract_images_from_pdf_bytes(pdf_bytes):
    """If needed: extract images from PDF (returns list of bytes)"""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    images = []
    for page in doc:
        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image['image']
            images.append(image_bytes)
    doc.close()
    return images

def split_text_to_chunks(text, chunk_size=800, overlap=100):
    """Split text into roughly chunk_size tokens/characters with overlap"""
    text = text.replace("\r\n", "\n")
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start = end - overlap
    return [c for c in chunks if c]
