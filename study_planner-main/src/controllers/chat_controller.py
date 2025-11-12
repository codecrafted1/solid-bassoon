from flask import Blueprint, request, jsonify
from src.database.db import get_firestore_client
from src.services.chat_agent import ChatAgent

chat_bp = Blueprint('chat', __name__)
agent = ChatAgent()

@chat_bp.route('/ask', methods=['POST'])
def ask_question():
    body = request.json or {}
    doc_id = body.get('doc_id')
    question = body.get('question')
    if not doc_id or not question:
        return jsonify({"error": "doc_id and question required"}), 400

    db = get_firestore_client()
    # Retrieve top chunks (simple strategy: first N; for better use embeddings)
    snapshots = db.collection('documents').document(doc_id).collection('chunks').limit(5).stream()
    context = "\n\n".join([snap.to_dict().get('text','') for snap in snapshots])

    answer = agent.ask(question, context)

    return jsonify({"answer": answer})
