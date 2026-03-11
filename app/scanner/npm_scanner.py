"""
npm scanner — queries the npm registry API to detect new package releases.
https://registry.npmjs.org/{package}/latest
"""

import httpx
from app.scanner.base_scanner import BaseScanner, ReleaseInfo
from app.utils.logger import get_logger

logger = get_logger(__name__)
NPM_REGISTRY_URL = "https://registry.npmjs.org/{package}"


class NpmScanner(BaseScanner):
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        self._client = http_client

    async def fetch_latest_release(self, package_name: str) -> ReleaseInfo:
        url = NPM_REGISTRY_URL.format(package=package_name)
        response = await self._client.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        latest_version = data.get("dist-tags", {}).get("latest", "")
        version_data = data.get("versions", {}).get(latest_version, {})
        dist = version_data.get("dist", {})

        return ReleaseInfo(
            name=package_name,
            ecosystem="npm",
            version=latest_version,
            release_date=data.get("time", {}).get(latest_version),
            author=str(version_data.get("author", "")),
            download_url=dist.get("tarball"),
            checksum_sha256=dist.get("integrity"),
            metadata={
                "repository": version_data.get("repository"),
                "dependencies": version_data.get("dependencies", {}),
                "scripts": version_data.get("scripts", {}),
            },
        )

    async def fetch_all_versions(self, package_name: str) -> list[ReleaseInfo]:
        url = NPM_REGISTRY_URL.format(package=package_name)
        response = await self._client.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        releases = []
        for version, version_data in data.get("versions", {}).items():
            dist = version_data.get("dist", {})
            releases.append(ReleaseInfo(
                name=package_name,
                ecosystem="npm",
                version=version,
                release_date=data.get("time", {}).get(version),
                author=str(version_data.get("author", "")),
                download_url=dist.get("tarball"),
                checksum_sha256=dist.get("integrity"),
                metadata={},
            ))
        return releases
