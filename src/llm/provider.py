
import os

from dotenv import load_dotenv

from src.llm.base import LLMProvider
from src.llm.gemini_provider import GeminiProvider
from src.llm.openai_provider import OpenAIProvider


def get_llm_provider() -> LLMProvider:
    """
    Return the LLM provider configured in the environment.
    """

    load_dotenv()

    provider_name = os.getenv("LLM_PROVIDER", "gemini").lower()

    if provider_name == "gemini":
        return GeminiProvider()

    if provider_name == "openai":
        return OpenAIProvider()

    raise ValueError(
        f"Unsupported LLM provider: {provider_name}. "
        "Choose 'gemini' or 'openai'."
    )
