from flask import Flask
from flask_cors import CORS
from src.database.db import init_firebase_app

def create_app():
    app = Flask(__name__)
    CORS(app)
    init_firebase_app()

    # Register controllers
    from src.controllers.reader_controller import reader_bp
    from src.controllers.flashcard_controller import flashcard_bp
    from src.controllers.quiz_controller import quiz_bp
    from src.controllers.planner_controller import planner_bp
    from src.controllers.chat_controller import chat_bp

    app.register_blueprint(reader_bp, url_prefix='/api/reader')
    app.register_blueprint(flashcard_bp, url_prefix='/api/flashcards')
    app.register_blueprint(quiz_bp, url_prefix='/api/quiz')
    app.register_blueprint(planner_bp, url_prefix='/api/planner')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
