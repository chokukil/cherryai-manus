import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Local OpenAI-compatible model configuration
# All LLM types now use the same local model
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "openai/gpt-oss-20b")
OPENAI_BASE_URL = os.getenv("OPENAI_API_BASE", "http://127.0.0.1:1234/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-local")

# Legacy configuration mapping for compatibility
# Map all LLM types to the same local model
REASONING_MODEL = OPENAI_MODEL
REASONING_BASE_URL = OPENAI_BASE_URL
REASONING_API_KEY = OPENAI_API_KEY

BASIC_MODEL = OPENAI_MODEL
BASIC_BASE_URL = OPENAI_BASE_URL
BASIC_API_KEY = OPENAI_API_KEY

VL_MODEL = OPENAI_MODEL
VL_BASE_URL = OPENAI_BASE_URL
VL_API_KEY = OPENAI_API_KEY

# Chrome Instance configuration
CHROME_INSTANCE_PATH = os.getenv("CHROME_INSTANCE_PATH")
BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS")
