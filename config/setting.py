from dotenv import load_dotenv
import os
from pathlib import Path

# Base directory of project
BASE_DIR = Path(__file__).resolve().parent.parent

# Prompt file path
EMAIL_PROMPT_PATH = BASE_DIR / "prompts" / "email_prompt.txt"


def load_email_prompt() -> str:
    """Load email prompt template from file"""
    return EMAIL_PROMPT_PATH.read_text(encoding="utf-8")


load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")

assert EMAIL_ADDRESS is not None, "EMAIL_ADDRESS not set!"
assert EMAIL_APP_PASSWORD is not None, "EMAIL_APP_PASSWORD not set!"
