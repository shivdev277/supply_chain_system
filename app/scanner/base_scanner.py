"""
Abstract base scanner.
Every registry scanner (PyPI, npm, Maven, …) must subclass this.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ReleaseInfo:
    name: str
    ecosystem: str
    version: str
    release_date: str | None
    author: str | None
    download_url: str | None
    checksum_sha256: str | None
    metadata: dict


class BaseScanner(ABC):
    """
    Subclasses implement `fetch_latest_release` and `fetch_all_versions`
    to retrieve package release data from the upstream registry.
    """

    @abstractmethod
    async def fetch_latest_release(self, package_name: str) -> ReleaseInfo:
        """Fetch metadata for the latest published version of a package."""
        ...

    @abstractmethod
    async def fetch_all_versions(self, package_name: str) -> list[ReleaseInfo]:
        """Return all published versions for a package, oldest first."""
        ...
