from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import uuid
import os
from src.database.db import get_storage_bucket, get_firestore_client
from src.services.reader_agent import ReaderAgent
from datetime import datetime

reader_bp = Blueprint('reader', __name__)
reader_agent = ReaderAgent()

@reader_bp.route('/upload', methods=['POST'])
def upload_file():
    """
    Expects: multipart/form-data with 'file' and 'user_id' (optional)
    Steps:
      - Upload file to Firebase Storage
      - Create Firestore document for doc metadata
      - Kick off ReaderAgent to extract text and create chunks (synchronous here for MVP)
    """
    file = request.files.get('file')
    user_id = request.form.get('user_id', 'anonymous')

    if not file:
        return jsonify({"error": "No file provided"}), 400

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    blob_name = f"{user_id}/{uuid.uuid4().hex}_{filename}"

    # Upload to Firebase Storage
    bucket = get_storage_bucket()
    blob = bucket.blob(blob_name)
    blob.upload_from_file(file, content_type=file.content_type)
    blob.make_public()  # optional; be careful in production

    file_url = blob.public_url

    # Create Firestore doc metadata
    db = get_firestore_client()
    doc_ref = db.collection('documents').document()
    metadata = {
        "user_id": user_id,
        "filename": filename,
        "storage_path": blob_name,
        "file_url": file_url,
        "uploaded_at": datetime.utcnow(),
        "status": "uploaded"
    }
    doc_ref.set(metadata)

    # Process file (extract text, chunk, index)
    # For MVP run synchronously. Replace with async worker in prod.
    try:
        processing_result = reader_agent.process_document_from_storage(blob_name, doc_ref.id)
        # update status
        doc_ref.update({"status": "processed", "processing_result": processing_result})
    except Exception as e:
        doc_ref.update({"status": "error", "error": str(e)})
        return jsonify({"error": str(e)}), 500

    return jsonify({"doc_id": doc_ref.id, "file_url": file_url, "processing_result": processing_result})
