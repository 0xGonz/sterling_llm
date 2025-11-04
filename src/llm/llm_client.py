"""LLM client for different providers."""

from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.schema import BaseLanguageModel
from ..config import settings
import logging

logger = logging.getLogger(__name__)


class LLMClient:
    """Factory for creating LLM clients."""

    @staticmethod
    def create_llm(
        provider: Optional[str] = None,
        temperature: float = 0.0,
        **kwargs
    ) -> BaseLanguageModel:
        """
        Create an LLM client based on provider.

        Args:
            provider: LLM provider ('openai' or 'anthropic')
            temperature: Temperature for generation
            **kwargs: Additional arguments for the LLM

        Returns:
            LLM client instance
        """
        provider = provider or settings.llm_provider

        if provider == "openai":
            if not settings.openai_api_key:
                raise ValueError("OpenAI API key not configured")

            logger.info(f"Creating OpenAI LLM with model {settings.openai_model}")
            return ChatOpenAI(
                openai_api_key=settings.openai_api_key,
                model_name=settings.openai_model,
                temperature=temperature,
                **kwargs
            )

        elif provider == "anthropic":
            if not settings.anthropic_api_key:
                raise ValueError("Anthropic API key not configured")

            logger.info(f"Creating Anthropic LLM with model {settings.anthropic_model}")
            return ChatAnthropic(
                anthropic_api_key=settings.anthropic_api_key,
                model=settings.anthropic_model,
                temperature=temperature,
                **kwargs
            )

        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
