"""Ollama API client for text generation."""

import requests

from app.config import settings


class OllamaClient:
    """Client for the Ollama /api/generate endpoint."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
    ) -> None:
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")
        self.model = model or settings.OLLAMA_MODEL

    def generate(self, prompt: str, stream: bool = False) -> str:
        """
        Send a prompt to Ollama and return the generated response.

        Args:
            prompt: The user's input text.
            stream: If True, returns streaming response (not implemented for simplicity).

        Returns:
            The model's generated text.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream,
        }
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")


def get_ollama_client() -> OllamaClient:
    """Factory for OllamaClient using app settings."""
    return OllamaClient()
