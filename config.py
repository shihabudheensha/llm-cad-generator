import os
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME: str = os.getenv("OLLAMA_MODEL", "qwen3:4b")
OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "outputs")
