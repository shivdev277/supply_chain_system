"""
Metadata normalizer — maps registry-specific parsed data into a single
canonical schema used by the risk engine, regardless of origin ecosystem.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from app.metadata.parser import ParsedPackageMeta


@dataclass
class NormalizedPackageMeta:
    name: str
    ecosystem: str
    version: str
    author: Optional[str]
    maintainers: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    has_install_hook: bool = False
    repository_url: Optional[str] = None
    release_date: Optional[str] = None
    checksum_sha256: Optional[str] = None


def normalize(ecosystem: str, parsed: ParsedPackageMeta) -> NormalizedPackageMeta:
    return NormalizedPackageMeta(
        name=parsed.name,
        ecosystem=ecosystem,
        version=parsed.version,
        author=parsed.author,
        maintainers=parsed.maintainers,
        dependencies=parsed.dependencies,
        has_install_hook=len(parsed.install_scripts) > 0,
        repository_url=parsed.repository_url,
        release_date=parsed.release_date,
        checksum_sha256=parsed.checksum_sha256,
    )
