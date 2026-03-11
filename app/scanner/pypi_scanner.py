"""
PyPI scanner — queries the PyPI JSON API to detect new package releases.
https://pypi.org/pypi/{package}/json
"""

import httpx
from app.scanner.base_scanner import BaseScanner, ReleaseInfo
from app.utils.logger import get_logger

logger = get_logger(__name__)
PYPI_JSON_URL = "https://pypi.org/pypi/{package}/json"


class PyPIScanner(BaseScanner):
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        self._client = http_client

    async def fetch_latest_release(self, package_name: str) -> ReleaseInfo:
        url = PYPI_JSON_URL.format(package=package_name)
        response = await self._client.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        info = data["info"]
        latest_version = info["version"]
        files = data["releases"].get(latest_version, [])
        sdist = next((f for f in files if f.get("packagetype") == "sdist"), files[0] if files else {})

        return ReleaseInfo(
            name=package_name,
            ecosystem="pypi",
            version=latest_version,
            release_date=sdist.get("upload_time"),
            author=info.get("author"),
            download_url=sdist.get("url"),
            checksum_sha256=sdist.get("digests", {}).get("sha256"),
            metadata={
                "home_page": info.get("home_page"),
                "project_urls": info.get("project_urls"),
                "requires_dist": info.get("requires_dist", []),
                "classifiers": info.get("classifiers", []),
            },
        )

    async def fetch_all_versions(self, package_name: str) -> list[ReleaseInfo]:
        url = PYPI_JSON_URL.format(package=package_name)
        response = await self._client.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        releases = []
        for version, files in data.get("releases", {}).items():
            if not files:
                continue
            f = files[0]
            releases.append(ReleaseInfo(
                name=package_name,
                ecosystem="pypi",
                version=version,
                release_date=f.get("upload_time"),
                author=data["info"].get("author"),
                download_url=f.get("url"),
                checksum_sha256=f.get("digests", {}).get("sha256"),
                metadata={},
            ))
        return releases
