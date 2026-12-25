"""Modular cricket data provider interface.

Allows integrating a legitimate third-party cricket API (e.g., CricAPI / Sportmonks)
via CRICKET_API_KEY and CRICKET_API_BASE_URL without changing frontend code.
When no external provider is configured, real-world live matches return empty
and the UI clearly distinguishes the DEMO LIVE simulator match.
"""

import logging
from typing import Any, Dict, List

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class CricketDataProvider:
    """Provider abstraction separating external live cricket feeds from the demo simulator."""

    @property
    def is_configured(self) -> bool:
        settings = get_settings()
        return bool(settings.cricket_api_key.strip() and settings.cricket_api_base_url.strip())

    def fetch_live_matches(self) -> List[Dict[str, Any]]:
        """Fetch real-world live matches from configured provider, or [] if unconfigured."""
        if not self.is_configured:
            return []

        settings = get_settings()
        url = f"{settings.cricket_api_base_url.rstrip('/')}/currentMatches"
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.get(url, params={"apikey": settings.cricket_api_key})
                resp.raise_for_status()
                payload = resp.json()
                data = payload.get("data", [])
                return [
                    {
                        "id": str(item.get("id")),
                        "name": item.get("name"),
                        "match_type": item.get("matchType", "").upper(),
                        "status": item.get("status", "LIVE"),
                        "venue": item.get("venue", "International Venue"),
                        "teams": item.get("teams", []),
                        "score": item.get("score", []),
                        "is_demo": False,
                        "source": "external_provider",
                    }
                    for item in data
                    if item.get("matchStarted") and not item.get("matchEnded")
                ]
        except Exception as exc:
            logger.warning("External cricket provider request failed: %s", exc)
            return []


cricket_provider = CricketDataProvider()
