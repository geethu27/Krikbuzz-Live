"""Google Gemini API client wrapper with safe availability checks and fallback."""

import asyncio
import logging
from typing import Optional

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class GeminiClient:
    """Thin async wrapper around the google-genai SDK."""

    def __init__(self) -> None:
        self._client = None

    def _get_client(self):
        settings = get_settings()
        if not settings.has_gemini_key:
            return None
        if self._client is None:
            try:
                from google import genai  # type: ignore

                self._client = genai.Client(api_key=settings.gemini_api_key.strip())
            except Exception as exc:
                logger.warning("Failed to initialize Gemini client: %s", exc)
                return None
        return self._client

    @property
    def is_available(self) -> bool:
        """Return True if Gemini API key is configured."""
        return get_settings().has_gemini_key

    async def generate_text(self, prompt: str, timeout_seconds: float = 8.0) -> Optional[str]:
        """Generate text from Gemini; returns None if unavailable or on error."""
        client = self._get_client()
        if client is None:
            return None

        settings = get_settings()

        def _call() -> Optional[str]:
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
            )
            text = getattr(response, "text", None)
            return text.strip() if text else None

        try:
            return await asyncio.wait_for(asyncio.to_thread(_call), timeout=timeout_seconds)
        except Exception as exc:
            logger.warning("Gemini API call failed, using fallback: %s", exc)
            return None


gemini_client = GeminiClient()
