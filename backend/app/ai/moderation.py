"""AI-based chat moderation with deterministic keyword fallback."""

import logging
import re
from typing import Tuple

from app.ai.gemini_client import gemini_client

logger = logging.getLogger(__name__)

# Deterministic fallback blocklist for abusive, hateful, or harmful content
_BLOCKED_PATTERNS = [
    r"\bfuck\w*\b",
    r"\bshit\w*\b",
    r"\bbitch\w*\b",
    r"\basshole\w*\b",
    r"\bbastard\w*\b",
    r"\bidiot\b",
    r"\bmoron\b",
    r"\bstupid\b",
    r"\bkill\s+yourself\b",
    r"\bkys\b",
    r"\bwhore\b",
    r"\bslut\b",
    r"\bdick\b",
    r"\bcunt\b",
]
_COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in _BLOCKED_PATTERNS]


def _passes_local_filter(text: str) -> Tuple[bool, str]:
    for pattern in _COMPILED_PATTERNS:
        if pattern.search(text):
            return False, "Message rejected by content moderation: abusive or inappropriate language."
    return True, "ok"


async def moderate_chat_message(text: str) -> Tuple[bool, str]:
    """Return (is_allowed, reason). Rejects abusive content before storage/broadcast."""
    allowed, reason = _passes_local_filter(text)
    if not allowed:
        return False, reason

    if gemini_client.is_available:
        prompt = (
            "You are a strict live sports chat moderator. Classify the following fan chat message as "
            "either SAFE or UNSAFE (abusive, hateful, harassing, threatening, or sexually explicit). "
            "Reply with ONLY one word: SAFE or UNSAFE.\n"
            f"Message: {text}"
        )
        verdict = await gemini_client.generate_text(prompt, timeout_seconds=4.0)
        if verdict:
            normalized = verdict.strip().upper()
            if normalized.startswith("UNSAFE"):
                return False, "Message rejected by AI content moderation."
            if normalized.startswith("SAFE"):
                return True, "ok"

    return True, "ok"
