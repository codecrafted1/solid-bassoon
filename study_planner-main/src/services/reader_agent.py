import io
import fitz  # PyMuPDF
from PIL import Image
import pytesseract
from src.database.db import get_storage_bucket, get_firestore_client
from src.utils.ocr_utils import ocr_image_bytes
from src.utils.pdf_utils import extract_text_from_pdf_bytes, split_text_to_chunks
from src.utils.vector_utils import embed_text  # optional embedding helper
from src.config import OPENAI_API_KEY
import os

class ReaderAgent:
    def __init__(self):
        self.bucket = get_storage_bucket()
        self.db = get_firestore_client()

    def download_blob_bytes(self, blob_name):
        blob = self.bucket.blob(blob_name)
        return blob.download_as_bytes()

    def process_document_from_storage(self, blob_name, doc_id):
        """
        Download file from storage, extract text (PDF or image), segment into chunks,
        create chunk documents in Firestore (collection: 'chunks').
        Returns summary metadata.
        """
        data = self.download_blob_bytes(blob_name)

        # Determine if PDF (simple check by magic bytes)
        if data[:4] == b'%PDF':
            full_text = extract_text_from_pdf_bytes(data)
        else:
            # treat as image
            full_text = ocr_image_bytes(data)

        # Simple segmentation into chunks (you can improve with LLM later)
        chunks = split_text_to_chunks(full_text, chunk_size=800)  # list of text chunks

        # Save chunks to Firestore and optionally compute embeddings
        chunks_col = self.db.collection('documents').document(doc_id).collection('chunks')
        saved_chunks = []
        for i, chunk in enumerate(chunks):
            chunk_doc = {
                "text": chunk,
                "index": i,
                "created_at":  firestore.SERVER_TIMESTAMP if hasattr(firestore, 'SERVER_TIMESTAMP') else None
            }
            # Optional: compute embedding and store it
            try:
                embedding = embed_text(chunk)  # returns list[float] or None if not configured
                chunk_doc["embedding"] = embedding
            except Exception:
                pass

            doc_ref = chunks_col.document()
            doc_ref.set(chunk_doc)
            saved_chunks.append({"chunk_id": doc_ref.id, "index": i})

        # Optionally detect headings/topics using a heuristic or an LLM prompt
        # For MVP we just return counts
        result = {
            "text_length": len(full_text),
            "num_chunks": len(chunks),
            "chunks": saved_chunks
        }
        return result
