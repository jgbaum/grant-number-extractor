import os
from openai import OpenAI

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "https://ollama.starkaman.com/v1")
MODEL = os.getenv("OLLAMA_MODEL", "gemma4:e4b")
DB_PATH = os.getenv("DB_PATH", "articles.db")

client = OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")
