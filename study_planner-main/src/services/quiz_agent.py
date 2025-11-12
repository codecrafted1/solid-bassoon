from src.utils.llm_utils import generate_quiz_questions

class QuizAgent:
    def generate_quiz(self, topic, text, level="medium", num_questions=3):
        return generate_quiz_questions(topic, text, level=level, num_questions=num_questions)
