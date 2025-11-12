import openai
import os
from src.config import OPENAI_API_KEY

openai.api_key = OPENAI_API_KEY

def generate_flashcards_from_text(topic, text, num_cards=3):
    prompt = f"""Create {num_cards} concise question-answer flashcards for the topic: {topic}
Use short Q and A pairs. Prefer definition/cloze style where possible.
Text:
{text}
Return as JSON array of objects: [{{"question": "...", "answer": "..."}}]
"""
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # adjust model as available
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=400
    )
    # Try to parse the assistant's text as JSON; if it isn't valid, return raw text
    content = resp.choices[0].message.content
    try:
        import json
        parsed = json.loads(content)
        return parsed
    except Exception:
        # fallback: return raw string in a single card
        return [{"question": f"Auto-generated for {topic}", "answer": content}]

def generate_quiz_questions(topic, text, level="medium", num_questions=3):
    prompt = f"""Create {num_questions} multiple choice questions for topic "{topic}" at {level} difficulty from the following text:
{text}
Return JSON array: [{{"question":"...", "options":["..."], "answer_index": 0}}]
"""
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role":"user", "content": prompt}],
        temperature=0.3,
        max_tokens=600
    )
    content = resp.choices[0].message.content
    try:
        import json
        return json.loads(content)
    except Exception:
        return [{"question": "Error parsing LLM output", "options": [], "answer_index": 0}]
def generate_answer_from_context(question, context):
    prompt = f"""
You are a study assistant. Use only the provided context to answer.
Context:
{context}

Question:
{question}

If the answer is not present in the context, say "Not found in provided materials."
"""
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role":"user", "content": prompt}],
        temperature=0.0,
        max_tokens=400
    )
    return resp.choices[0].message.content
