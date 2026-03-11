"""
Metadata parser — extracts structured fields from raw registry API responses.
Each registry has its own quirks; this module abstracts them away.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ParsedPackageMeta:
    name: str
    version: str
    author: Optional[str]
    maintainers: List[str]
    dependencies: List[str]
    install_scripts: List[str]
    repository_url: Optional[str]
    release_date: Optional[str]
    checksum_sha256: Optional[str]


def parse_pypi_metadata(raw: dict) -> ParsedPackageMeta:
    info = raw.get("info", {})
    version = info.get("version", "")
    files = raw.get("releases", {}).get(version, [])
    sdist = next((f for f in files if f.get("packagetype") == "sdist"), files[0] if files else {})

    return ParsedPackageMeta(
        name=info.get("name", ""),
        version=version,
        author=info.get("author"),
        maintainers=info.get("maintainer", "").split(",") if info.get("maintainer") else [],
        dependencies=info.get("requires_dist") or [],
        install_scripts=[],  # PyPI does not expose install hooks in the JSON API
        repository_url=info.get("home_page"),
        release_date=sdist.get("upload_time"),
        checksum_sha256=sdist.get("digests", {}).get("sha256"),
    )


def parse_npm_metadata(raw: dict, version: str) -> ParsedPackageMeta:
    version_data = raw.get("versions", {}).get(version, {})
    dist = version_data.get("dist", {})
    scripts = version_data.get("scripts", {})

    return ParsedPackageMeta(
        name=raw.get("name", ""),
        version=version,
        author=str(version_data.get("author", "")),
        maintainers=[m.get("name", "") for m in raw.get("maintainers", [])],
        dependencies=list(version_data.get("dependencies", {}).keys()),
        install_scripts=[v for k, v in scripts.items() if "install" in k.lower()],
        repository_url=(version_data.get("repository") or {}).get("url"),
        release_date=raw.get("time", {}).get(version),
        checksum_sha256=dist.get("integrity"),
    )
