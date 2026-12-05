
import os
from pathlib import Path
from typing import Type, TypeVar

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

from src.llm.base import LLMProvider


T = TypeVar("T", bound=BaseModel)


class GeminiProvider(LLMProvider):
    """
    Google Gemini implementation of the LLMProvider interface.

    Uses Gemini structured output to generate responses
    validated with Pydantic.
    """

    def __init__(self, model: str | None = None):
        """
        Initialize the Gemini client.

        Args:
            model: Gemini model name.
                   Defaults to GEMINI_MODEL from .env.
        """

        # Locate the project root.
        project_root = Path(__file__).resolve().parents[2]

        # Load environment variables.
        load_dotenv(dotenv_path=project_root / ".env")

        # Retrieve the API key.
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        # Retrieve the model name.
        self.model = (
            model
            or os.getenv("GEMINI_MODEL")
        )

        if not self.model:
            raise ValueError(
                "GEMINI_MODEL is missing. "
                "Please configure it in your .env file."
            )

        # Initialize the Gemini client.
        self.client = genai.Client(api_key=api_key)

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
    ) -> T:
        """
        Generate a structured response using Gemini.

        Args:
            system_prompt: Instructions defining the LLM's role.
            user_prompt: Content sent to the LLM.
            response_model: Pydantic model for the expected output.

        Returns:
            A validated Pydantic object.
        """

        response = self.client.models.generate_content(
            model=self.model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=response_model,
            ),
        )

        response_text = response.text

        if not response_text:
            raise ValueError(
                "Gemini did not return a structured response."
            )

        # Parse and validate the JSON using Pydantic.
        parsed_result = response_model.model_validate_json(
            response_text
        )

        return parsed_result
