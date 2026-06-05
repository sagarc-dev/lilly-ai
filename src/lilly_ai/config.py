from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
PROMPTS_DIR = ROOT_DIR / "prompts"

DEFAULT_MODEL = "llama3.1:8b"
DEFAULT_OLLAMA_URL = "http://localhost:11434/api/generate"
MAX_HISTORY_MESSAGES = 30

PERSONALITY_FILE = PROMPTS_DIR / "personality.txt"
EXAMPLES_FILE = PROMPTS_DIR / "examples.txt"

