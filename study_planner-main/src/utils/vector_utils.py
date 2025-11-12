import openai
import numpy as np
from src.config import OPENAI_API_KEY
openai.api_key = OPENAI_API_KEY

def embed_text(text, model="text-embedding-3-small"):
    resp = openai.Embedding.create(input=text, model=model)
    embeddings = resp['data'][0]['embedding']
    return embeddings  # list[float]
