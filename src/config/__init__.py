from .env import (
    # Local OpenAI-compatible model
    OPENAI_MODEL,
    OPENAI_BASE_URL,
    OPENAI_API_KEY,
    # Reasoning LLM
    REASONING_MODEL,
    REASONING_BASE_URL,
    REASONING_API_KEY,
    # Basic LLM
    BASIC_MODEL,
    BASIC_BASE_URL,
    BASIC_API_KEY,
    # Vision-language LLM
    VL_MODEL,
    VL_BASE_URL,
    VL_API_KEY,
    # Other configurations
    CHROME_INSTANCE_PATH,
    BROWSER_HEADLESS
)
from .tools import DDGS_MAX_RESULTS

# Team configuration
# Fix: Remove 'planner' from TEAM_MEMBERS as it's controlled by coordinator, not supervisor
TEAM_MEMBERS = ["researcher", "coder", "browser", "reporter"]

__all__ = [
    # Local OpenAI-compatible model
    "OPENAI_MODEL",
    "OPENAI_BASE_URL",
    "OPENAI_API_KEY",
    # Reasoning LLM
    "REASONING_MODEL",
    "REASONING_BASE_URL",
    "REASONING_API_KEY",
    # Basic LLM
    "BASIC_MODEL",
    "BASIC_BASE_URL",
    "BASIC_API_KEY",
    # Vision-language LLM
    "VL_MODEL",
    "VL_BASE_URL",
    "VL_API_KEY",
    # Other configurations
    "TEAM_MEMBERS",
    "DDGS_MAX_RESULTS",
    "CHROME_INSTANCE_PATH",
    "BROWSER_HEADLESS"
]
