from src.utils.llm_utils import generate_answer_from_context

class ChatAgent:
    def ask(self, question, context):
        return generate_answer_from_context(question, context)
