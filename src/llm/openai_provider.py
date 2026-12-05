
import os
from pathlib import Path
from typing import Type, TypeVar

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

from src.llm.base import LLMProvider


T = TypeVar("T", bound=BaseModel)


class OpenAIProvider(LLMProvider):
    """
    OpenAI implementation of the LLMProvider interface.

    Uses the OpenAI Responses API to generate
    structured outputs validated with Pydantic.
    """

    def __init__(self, model: str | None = None):
        """
        Initialize the OpenAI client.

        Args:
            model: OpenAI model name.
                   Defaults to OPENAI_MODEL from .env.
        """

        # Locate the project root independently of the
        # directory from which the application is launched.
        project_root = Path(__file__).resolve().parents[2]

        # Load environment variables from the project .env file.
        load_dotenv(dotenv_path=project_root / ".env")

        # Retrieve the API key.
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        # Retrieve the model name.
        self.model = (
            model
            or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        )

        # Initialize the OpenAI client.
        self.client = OpenAI(api_key=api_key)

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
    ) -> T:
        """
        Generate a structured response using OpenAI.

        Args:
            system_prompt: Instructions defining the LLM's role.
            user_prompt: Content sent to the LLM.
            response_model: Pydantic model for the expected output.

        Returns:
            A validated Pydantic object.
        """

        response = self.client.responses.parse(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            text_format=response_model,
        )

        parsed_result = response.output_parsed

        if parsed_result is None:
            raise ValueError(
                "OpenAI did not return a valid structured response."
            )

        return parsed_result
