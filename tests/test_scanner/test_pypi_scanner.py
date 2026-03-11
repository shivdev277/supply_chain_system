"""
Unit tests for the PyPI scanner — uses httpx mock transport to avoid live network calls.
"""

import pytest
import httpx
from unittest.mock import AsyncMock, patch
import json

from app.scanner.pypi_scanner import PyPIScanner


FAKE_PYPI_RESPONSE = {
    "info": {
        "name": "requests",
        "version": "2.31.0",
        "author": "Kenneth Reitz",
        "home_page": "https://requests.readthedocs.io",
        "requires_dist": ["urllib3"],
        "project_urls": {},
        "classifiers": [],
        "maintainer": "",
    },
    "releases": {
        "2.31.0": [
            {
                "packagetype": "sdist",
                "url": "https://files.pythonhosted.org/packages/requests-2.31.0.tar.gz",
                "upload_time": "2023-05-22T15:00:00",
                "digests": {"sha256": "abc123"},
            }
        ]
    },
}


@pytest.mark.asyncio
async def test_fetch_latest_release_pypi():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=json.dumps(FAKE_PYPI_RESPONSE).encode())

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        scanner = PyPIScanner(client)
        release = await scanner.fetch_latest_release("requests")

    assert release.name == "requests"
    assert release.version == "2.31.0"
    assert release.checksum_sha256 == "abc123"
    assert release.author == "Kenneth Reitz"
    assert release.ecosystem == "pypi"
