
from abc import ABC, abstractmethod
from typing import TypeVar, Type

from pydantic import BaseModel


T = TypeVar("T", bound=BaseModel)


class LLMProvider(ABC):
    """
    Abstract interface for all LLM providers.

    Every provider must implement structured generation.
    """

    @abstractmethod
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
    ) -> T:
        """
        Generate a structured response using an LLM.

        Args:
            system_prompt: Instructions defining the LLM's role.
            user_prompt: Content or question sent to the LLM.
            response_model: Pydantic model defining the expected output.

        Returns:
            A validated instance of the requested Pydantic model.
        """
        pass
