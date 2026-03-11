"""
Heuristic signals — individual, independently-testable checks that each
return a numeric penalty (0.0–1.0) contributing to the final risk score.
"""

from datetime import datetime, timezone
from app.metadata.normalizer import NormalizedPackageMeta
from app.scanner.base_scanner import ReleaseInfo


def score_install_hook(meta: NormalizedPackageMeta) -> float:
    """Packages with install hooks can execute arbitrary code at install time."""
    return 0.4 if meta.has_install_hook else 0.0


def score_new_maintainer(meta: NormalizedPackageMeta, known_maintainers: list[str]) -> float:
    """
    A new, previously-unseen maintainer publishing a release is a red flag
    for account takeover attacks.
    """
    if not known_maintainers:
        return 0.0
    unknown = [m for m in meta.maintainers if m not in known_maintainers]
    return min(0.5 * len(unknown), 0.5)


def score_rapid_version_bump(
    release_date: str | None,
    previous_release_date: str | None,
) -> float:
    """
    Unusually rapid successive releases (< 1 hour apart) may indicate
    an automated malicious publish pipeline.
    """
    if not release_date or not previous_release_date:
        return 0.0
    try:
        t1 = datetime.fromisoformat(release_date.replace("Z", "+00:00"))
        t0 = datetime.fromisoformat(previous_release_date.replace("Z", "+00:00"))
        delta_hours = abs((t1 - t0).total_seconds()) / 3600
        if delta_hours < 1:
            return 0.35
    except ValueError:
        pass
    return 0.0


def score_checksum_mismatch(expected: str | None, actual: str | None) -> float:
    """A checksum mismatch for a re-tagged version is a critical supply chain indicator."""
    if not expected or not actual:
        return 0.0
    return 0.9 if expected != actual else 0.0


def score_missing_repository(meta: NormalizedPackageMeta) -> float:
    """Packages without a linked source repository are harder to audit."""
    return 0.15 if not meta.repository_url else 0.0


def score_typosquatting(package_name: str, known_popular: list[str], threshold: int = 2) -> float:
    """
    Simple edit-distance check against a list of well-known packages to
    detect typosquatting attempts.
    """
    from difflib import SequenceMatcher

    for popular in known_popular:
        ratio = SequenceMatcher(None, package_name.lower(), popular.lower()).ratio()
        # High similarity but NOT identical → suspicious
        if 0.75 < ratio < 1.0:
            return 0.6
    return 0.0
