"""
Metadata fetcher — downloads raw package metadata from external registries.
Separated from the scanner so caching / retry logic lives in one place.
"""

import httpx
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MetadataFetcher:
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        self._client = http_client

    async def fetch_json(self, url: str) -> dict:
        """Fetch and return parsed JSON from a registry endpoint."""
        logger.debug("Fetching metadata from %s", url)
        response = await self._client.get(url, timeout=20)
        response.raise_for_status()
        return response.json()

    async def download_tarball(self, url: str) -> bytes:
        """Stream and return raw bytes for a package tarball."""
        response = await self._client.get(url, timeout=60, follow_redirects=True)
        response.raise_for_status()
        return response.content
