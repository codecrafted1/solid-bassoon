from flask import Blueprint, request, jsonify
from src.database.db import get_firestore_client
from src.services.quiz_agent import QuizAgent

quiz_bp = Blueprint('quiz', __name__)
agent = QuizAgent()

@quiz_bp.route('/generate', methods=['POST'])
def generate_quiz():
    body = request.json or {}
    doc_id = body.get('doc_id')
    level = body.get('level', 'medium')
    num_questions = body.get('num_questions', 3)

    if not doc_id:
        return jsonify({"error": "doc_id required"}), 400

    db = get_firestore_client()
    # get text from first few chunks
    chunks = db.collection('documents').document(doc_id).collection('chunks').limit(6).stream()
    combined_text = "\n".join([c.to_dict().get('text','') for c in chunks])
    topic = body.get('topic', f"Document {doc_id}")

    questions = agent.generate_quiz(topic, combined_text, level=level, num_questions=num_questions)

    # Save to Firestore collection: documents/{doc_id}/quizzes
    quiz_doc = db.collection('documents').document(doc_id).collection('quizzes').document()
    quiz_doc.set({"questions": questions})
    return jsonify({"quiz_id": quiz_doc.id, "questions": questions})
