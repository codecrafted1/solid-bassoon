from flask import Blueprint, request, jsonify
from src.database.db import get_firestore_client
from src.services.flashcard_agent import FlashcardAgent

flashcard_bp = Blueprint('flashcard', __name__)
agent = FlashcardAgent()

@flashcard_bp.route('/generate', methods=['POST'])
def generate_flashcards():
    """
    Expects JSON: { "doc_id": "<firestore doc id>", "chunk_ids": [..] (optional), "num_cards": 3 }
    If chunk_ids omitted, use first N chunks.
    """
    body = request.json or {}
    doc_id = body.get('doc_id')
    chunk_ids = body.get('chunk_ids', None)
    num_cards = body.get('num_cards', 3)

    if not doc_id:
        return jsonify({"error": "doc_id required"}), 400

    db = get_firestore_client()
    chunks_ref = db.collection('documents').document(doc_id).collection('chunks')

    if chunk_ids:
        chunks = [chunks_ref.document(cid).get().to_dict() for cid in chunk_ids]
    else:
        # get first 5 chunks
        snapshots = chunks_ref.limit(5).stream()
        chunks = [snap.to_dict() for snap in snapshots]

    # Combine chunk texts
    combined_text = "\n\n".join([c["text"] for c in chunks if c and "text" in c])
    topic = body.get('topic', f"Document {doc_id}")

    flashcards = agent.create_flashcards(topic, combined_text, num_cards=num_cards)

    # Save flashcards to Firestore: collection documents/{doc_id}/flashcards
    fc_col = db.collection('documents').document(doc_id).collection('flashcards')
    saved = []
    for card in flashcards:
        ref = fc_col.document()
        ref.set(card)
        saved.append({"id": ref.id, "card": card})

    return jsonify({"saved": saved})
